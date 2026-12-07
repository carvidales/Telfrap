"""El bot de Telegram dentro del servicio: recepción por polling (§4.5).

Solo puede haber una instancia en polling por bot: dos a la vez con el mismo token
provocan un conflicto. El modo webhook llega con el paso 5.1.
"""

import asyncio
import logging
from contextlib import suppress
from typing import Any, Literal

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    BotCommand,
    BotCommandScopeAllPrivateChats,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    Update,
)

from app.assistant import Assistant
from app.commands.basic import MENU
from app.config import Settings
from app.db import Sessions
from app.messages import OutboundMessage
from app.telegram.receiver import TelegramReceiver, purge_old_updates

logger = logging.getLogger(__name__)

# Solo los tipos de actualización que se atienden: mensajes y pulsaciones de botón.
ALLOWED_UPDATES = ["message", "callback_query"]

MAX_RETRY_DELAY = 60.0

Status = Literal["starting", "polling", "error", "stopped"]


class AiogramApi:
    """Envío por la API de Telegram."""

    def __init__(self, bot: Bot) -> None:
        self._bot = bot

    async def send(self, message: OutboundMessage) -> None:
        markup = None
        if message.buttons:
            markup = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=b.label, callback_data=b.payload) for b in row]
                    for row in message.buttons
                ]
            )
        await self._bot.send_message(
            chat_id=int(message.conversation_id), text=message.text, reply_markup=markup
        )

    async def close_buttons(self, callback: CallbackQuery) -> None:
        """Contesta a la pulsación y quita los botones del mensaje, para que no se repita."""
        # Telegram rechaza las pulsaciones antiguas y los mensajes que ya no tienen botones.
        with suppress(TelegramBadRequest):
            await self._bot.answer_callback_query(callback.id)
        if isinstance(callback.message, Message):
            with suppress(TelegramBadRequest):
                await self._bot.edit_message_reply_markup(
                    chat_id=callback.message.chat.id,
                    message_id=callback.message.message_id,
                    reply_markup=None,
                )


def build_dispatcher(receiver: TelegramReceiver) -> Dispatcher:
    """Dispatcher de aiogram que entrega cada actualización al receptor."""
    dispatcher = Dispatcher()

    async def on_event(_event: Any, event_update: Update) -> None:
        await receiver.handle_update(event_update)

    dispatcher.message.register(on_event)
    dispatcher.callback_query.register(on_event)
    return dispatcher


class TelegramBot:
    """Arranca y para el polling, y lo reintenta si Telegram no responde."""

    def __init__(self, settings: Settings, sessions: Sessions, retry_delay: float = 1.0) -> None:
        if settings.telegram_bot_token is None:
            raise ValueError("Falta TELEGRAM_BOT_TOKEN")
        self._sessions = sessions
        self._retry_delay = retry_delay
        self._bot = Bot(token=settings.telegram_bot_token.get_secret_value())
        admin = settings.telegram_admin_id
        assistant = Assistant(sessions, admin_conversation_id=str(admin) if admin else None)
        receiver = TelegramReceiver(sessions, assistant, AiogramApi(self._bot))
        self._dispatcher = build_dispatcher(receiver)
        self._dispatcher.startup.register(self._on_startup)
        self._task: asyncio.Task[None] | None = None
        self.status: Status = "stopped"

    async def start(self) -> None:
        self.status = "starting"
        self._task = asyncio.create_task(self._run(), name="telegram-polling")

    async def stop(self) -> None:
        if self._task is None:
            return
        # stop_polling falla si el polling no llegó a arrancar (por ejemplo, en un reintento).
        with suppress(RuntimeError):
            await self._dispatcher.stop_polling()
        self._task.cancel()
        with suppress(asyncio.CancelledError):
            await self._task
        self._task = None
        await self._bot.session.close()
        self.status = "stopped"
        logger.info("Bot de Telegram detenido")

    async def _run(self) -> None:
        delay = self._retry_delay
        while True:
            try:
                await self._dispatcher.start_polling(
                    self._bot,
                    allowed_updates=ALLOWED_UPDATES,
                    handle_signals=False,  # las señales las atiende uvicorn
                    close_bot_session=False,
                )
                return  # parada ordenada
            except Exception as exc:
                self.status = "error"
                # El texto del error puede llevar la URL con el token: los logs lo tapan.
                logger.error(
                    "El bot no ha podido conectar con Telegram; se reintenta",
                    extra={
                        "error": type(exc).__name__,
                        "detail": str(exc)[:200],
                        "retry_in": delay,
                    },
                )
                await asyncio.sleep(delay)
                delay = min(delay * 2, MAX_RETRY_DELAY)

    async def _on_startup(self) -> None:
        """Se ejecuta justo antes de empezar a recibir."""
        commands = [BotCommand(command=name, description=text) for name, text in MENU]
        await self._bot.set_my_commands(commands, scope=BotCommandScopeAllPrivateChats())
        try:
            purged = await purge_old_updates(self._sessions)
        except Exception as exc:
            logger.warning(
                "No se pudieron purgar las actualizaciones antiguas",
                extra={"error": type(exc).__name__},
            )
        else:
            if purged:
                logger.info("Actualizaciones antiguas purgadas", extra={"count": purged})
        self.status = "polling"
        logger.info("Bot de Telegram recibiendo por polling")


async def fetch_bot_username(settings: Settings) -> str | None:
    """Usuario del bot (sin @), para componer los enlaces de invitación. None si no se
    puede consultar."""
    if settings.telegram_bot_token is None:
        return None
    bot = Bot(token=settings.telegram_bot_token.get_secret_value())
    try:
        return (await bot.get_me()).username
    except Exception:
        return None
    finally:
        await bot.session.close()
