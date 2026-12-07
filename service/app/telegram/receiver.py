"""Recorrido de una actualización de Telegram: deduplicar, normalizar, atender y responder."""

import logging
from contextlib import suppress
from datetime import timedelta
from typing import Protocol

from aiogram.types import CallbackQuery, Update
from sqlalchemy import delete, func, update
from sqlalchemy.dialects.postgresql import insert

from app.assistant import Assistant
from app.db import Sessions
from app.messages import OutboundMessage
from app.telegram.models import TelegramUpdate
from app.telegram.normalize import kind, normalize, sender_id

logger = logging.getLogger(__name__)

ERROR_REPLY = "Algo ha fallado y no he podido atender tu mensaje. Inténtalo de nuevo."

# Telegram guarda las actualizaciones sin entregar como mucho 24 horas: pasado ese plazo
# ya no puede reenviarlas. Se conservan 30 días como registro, igual que los logs (§14).
RETENTION = timedelta(days=30)


class TelegramApi(Protocol):
    """Lo que el receptor necesita de Telegram. En las pruebas se sustituye por un doble."""

    async def send(self, message: OutboundMessage) -> None: ...

    async def close_buttons(self, callback: CallbackQuery) -> None: ...


class TelegramReceiver:
    def __init__(self, sessions: Sessions, assistant: Assistant, api: TelegramApi) -> None:
        self._sessions = sessions
        self._assistant = assistant
        self._api = api

    async def handle_update(self, update_: Update) -> None:
        """Atiende una actualización, una sola vez por `update_id`."""
        if not await self._claim(update_):
            logger.info(
                "Actualización repetida: se descarta", extra={"update_id": update_.update_id}
            )
            return
        outcome = "error"
        try:
            outcome = await self._process(update_)
        except Exception:
            logger.exception(
                "Fallo al atender una actualización", extra={"update_id": update_.update_id}
            )
            await self._apologize(update_)
        finally:
            await self._finish(update_.update_id, outcome)

    async def _process(self, update_: Update) -> str:
        if update_.callback_query is not None:
            # Se contesta siempre a la pulsación, para que el botón no se quede esperando.
            await self._api.close_buttons(update_.callback_query)
        message = normalize(update_)
        if message is None:
            return "ignored"
        result = await self._assistant.handle(message)
        for outbound in result.messages:
            if outbound.conversation_id == message.conversation_id:
                await self._api.send(outbound)
                continue
            # Los avisos a terceros (el administrador) no deben estropear la respuesta.
            try:
                await self._api.send(outbound)
            except Exception as exc:
                logger.warning("No se pudo enviar un aviso", extra={"error": type(exc).__name__})
        return result.outcome

    async def _apologize(self, update_: Update) -> None:
        message = normalize(update_)
        if message is None:
            return
        reply = OutboundMessage(conversation_id=message.conversation_id, text=ERROR_REPLY)
        with suppress(Exception):
            await self._api.send(reply)

    async def _claim(self, update_: Update) -> bool:
        """Anota la actualización. Devuelve False si ya estaba anotada."""
        stmt = (
            insert(TelegramUpdate)
            .values(update_id=update_.update_id, kind=kind(update_), sender_id=sender_id(update_))
            .on_conflict_do_nothing()
            .returning(TelegramUpdate.update_id)
        )
        async with self._sessions.begin() as session:
            return (await session.execute(stmt)).scalar_one_or_none() is not None

    async def _finish(self, update_id: int, outcome: str) -> None:
        stmt = (
            update(TelegramUpdate)
            .where(TelegramUpdate.update_id == update_id)
            .values(outcome=outcome, processed_at=func.now())
        )
        async with self._sessions.begin() as session:
            await session.execute(stmt)


async def purge_old_updates(sessions: Sessions) -> int:
    """Borra las actualizaciones anotadas hace más de `RETENTION`."""
    stmt = delete(TelegramUpdate).where(TelegramUpdate.received_at < func.now() - RETENTION)
    async with sessions.begin() as session:
        return (await session.execute(stmt)).rowcount
