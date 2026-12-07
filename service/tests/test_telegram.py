"""Recepción de Telegram con actualizaciones simuladas (paso 2.5): remitentes no
autorizados (T01), deduplicación (T08) y errores. No se conecta con Telegram."""

import asyncio

import pytest
from aiogram import Bot
from sqlalchemy import select, text

from app.assistant import GENERIC_REPLY, Assistant
from app.auth import partners
from app.commands import basic
from app.telegram.bot import build_dispatcher
from app.telegram.models import TelegramUpdate
from app.telegram.receiver import ERROR_REPLY, TelegramReceiver, purge_old_updates
from tests.basedatos import needs_database
from tests.updates import FakeApi, button_update, photo_update, text_update, voice_update

pytestmark = [needs_database, pytest.mark.anyio]

STRANGER = 555
PARTNER = 42
TOKEN = "123456:" + "A" * 35


@pytest.fixture
def api():
    return FakeApi()


@pytest.fixture
def receiver(sessions, api):
    return TelegramReceiver(sessions, Assistant(sessions), api)


@pytest.fixture
async def partner(sessions):
    """Un socio ya vinculado a la cuenta de Telegram PARTNER."""
    async with sessions.begin() as session:
        created = await partners.create(session, "Usuario de prueba 1")
        code = await partners.invite(session, created.id)
        return await partners.redeem(session, "telegram", str(PARTNER), code)


async def stored(sessions) -> dict[int, TelegramUpdate]:
    async with sessions() as session:
        rows = (await session.execute(select(TelegramUpdate))).scalars()
        return {row.update_id: row for row in rows}


async def test_t01_desconocido_no_recibe_datos_y_queda_registrado(
    receiver, api, sessions, app_logs
):
    await receiver.handle_update(text_update(1, STRANGER, "/buscar Javier Martínez"))

    assert api.texts() == [GENERIC_REPLY]
    assert api.sent[0].conversation_id == str(STRANGER)
    assert api.sent[0].buttons == []

    row = (await stored(sessions))[1]
    assert (row.outcome, row.sender_id, row.kind) == ("unauthorized", STRANGER, "message")
    assert row.processed_at is not None

    warning = next(r for r in app_logs if r.levelname == "WARNING")
    assert warning.sender == str(STRANGER)
    # El contenido del mensaje no llega a los logs.
    assert not any("Javier" in r.getMessage() or "Javier" in str(vars(r)) for r in app_logs)


async def test_t01_la_misma_respuesta_para_cualquier_mensaje(receiver, api, sessions, partner):
    updates = [
        text_update(1, STRANGER, "hola"),
        text_update(2, STRANGER, "/start"),
        text_update(3, STRANGER, "/start codigo-inventado"),
        text_update(4, STRANGER, "/ayuda"),
        text_update(5, STRANGER, "/prueba"),
        voice_update(6, STRANGER),
        photo_update(7, STRANGER),
        button_update(8, STRANGER, basic.CONFIRM),
    ]
    for update in updates:
        await receiver.handle_update(update)

    assert api.texts() == [GENERIC_REPLY] * len(updates)
    assert {row.outcome for row in (await stored(sessions)).values()} == {"unauthorized"}


async def test_un_socio_recibe_la_ayuda(receiver, api, sessions, partner):
    await receiver.handle_update(text_update(1, PARTNER, "/ayuda"))
    assert api.texts() == [basic.HELP]
    assert (await stored(sessions))[1].outcome == "handled"


async def test_t08_una_actualizacion_reenviada_se_atiende_una_vez(receiver, api, partner):
    update = text_update(7, PARTNER, "/ayuda")
    await receiver.handle_update(update)
    await receiver.handle_update(update)
    assert api.texts() == [basic.HELP]


async def test_un_reinicio_no_reprocesa_mensajes(sessions, partner):
    update = text_update(7, PARTNER, "/ayuda")
    before = FakeApi()
    await TelegramReceiver(sessions, Assistant(sessions), before).handle_update(update)
    # Tras reiniciar, Telegram vuelve a entregar lo que no se le había confirmado.
    after = FakeApi()
    await TelegramReceiver(sessions, Assistant(sessions), after).handle_update(update)
    assert before.texts() == [basic.HELP]
    assert after.texts() == []


async def test_dos_entregas_simultaneas_se_atienden_una_vez(receiver, api, partner):
    update = text_update(7, PARTNER, "/ayuda")
    await asyncio.gather(*(receiver.handle_update(update) for _ in range(5)))
    assert api.texts() == [basic.HELP]


async def test_los_chats_de_grupo_se_ignoran(receiver, api, sessions, partner):
    await receiver.handle_update(text_update(1, PARTNER, "/ayuda", chat_type="group"))
    assert api.sent == []
    assert (await stored(sessions))[1].outcome == "ignored"


async def test_botones_de_prueba(receiver, api, sessions, partner):
    await receiver.handle_update(text_update(1, PARTNER, "/prueba"))
    assert [b.label for b in api.sent[0].buttons[0]] == ["Confirmar", "Cancelar"]

    await receiver.handle_update(button_update(2, PARTNER, basic.CONFIRM))
    await receiver.handle_update(button_update(3, PARTNER, basic.CANCEL))

    assert api.texts()[1:] == [basic.TEST_CONFIRMED, basic.TEST_CANCELLED]
    # Cada pulsación se contesta y se quitan los botones del mensaje.
    assert api.closed == ["cb2", "cb3"]
    assert (await stored(sessions))[2].kind == "callback_query"


async def test_un_fallo_se_registra_y_no_se_reintenta(sessions, api, partner, app_logs):
    class Broken(Assistant):
        async def handle(self, message):
            raise RuntimeError("fallo simulado")

    receiver = TelegramReceiver(sessions, Broken(sessions), api)
    update = text_update(1, PARTNER, "nota sobre Javier Martínez")
    await receiver.handle_update(update)
    await receiver.handle_update(update)

    assert api.texts() == [ERROR_REPLY]
    assert (await stored(sessions))[1].outcome == "error"
    assert any(r.levelname == "ERROR" for r in app_logs)
    assert not any("Javier" in r.getMessage() for r in app_logs)


async def test_el_dispatcher_entrega_mensajes_y_pulsaciones(receiver, api, partner):
    dispatcher = build_dispatcher(receiver)
    bot = Bot(token=TOKEN)
    try:
        await dispatcher.feed_update(bot, text_update(1, PARTNER, "/prueba"))
        await dispatcher.feed_update(bot, button_update(2, PARTNER, basic.CANCEL))
    finally:
        await bot.session.close()
    assert api.texts() == [basic.TEST_PROPOSAL, basic.TEST_CANCELLED]


async def test_purga_de_actualizaciones_antiguas(receiver, sessions, partner):
    await receiver.handle_update(text_update(1, PARTNER, "/ayuda"))
    await receiver.handle_update(text_update(2, PARTNER, "/ayuda"))
    async with sessions.begin() as session:
        await session.execute(
            text(
                "UPDATE telegram_updates SET received_at = now() - interval '31 days' "
                "WHERE update_id = 1"
            )
        )
    assert await purge_old_updates(sessions) == 1
    assert list(await stored(sessions)) == [2]
