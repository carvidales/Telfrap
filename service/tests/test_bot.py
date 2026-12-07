"""El bot dentro del servicio: envío por la API de Telegram y reintentos del polling."""

import asyncio

import pytest
from aiogram import Dispatcher
from aiogram.exceptions import TelegramBadRequest, TelegramNetworkError
from aiogram.methods import GetMe

from app.config import Settings
from app.messages import Button, OutboundMessage
from app.telegram.bot import ALLOWED_UPDATES, AiogramApi, TelegramBot
from tests.updates import button_update

pytestmark = pytest.mark.anyio

TOKEN = "123456:" + "A" * 35


class RecordingBot:
    """Doble del cliente de aiogram: anota las llamadas."""

    def __init__(self, fail: bool = False) -> None:
        self.calls: list[tuple[str, dict]] = []
        self._fail = fail

    def __getattr__(self, name: str):
        async def method(*args, **kwargs):
            self.calls.append((name, {**kwargs, "args": args}))
            if self._fail:
                raise TelegramBadRequest(method=GetMe(), message="query is too old")

        return method


async def test_envia_texto_sin_botones():
    bot = RecordingBot()
    await AiogramApi(bot).send(OutboundMessage(conversation_id="42", text="Hola"))
    (name, kwargs) = bot.calls[0]
    assert name == "send_message"
    assert (kwargs["chat_id"], kwargs["text"], kwargs["reply_markup"]) == (42, "Hola", None)


async def test_envia_los_botones_como_teclado_en_linea():
    bot = RecordingBot()
    buttons = [[Button(label="Confirmar", payload="a"), Button(label="Cancelar", payload="b")]]
    await AiogramApi(bot).send(OutboundMessage(conversation_id="42", text="¿?", buttons=buttons))
    keyboard = bot.calls[0][1]["reply_markup"].inline_keyboard
    assert [[(b.text, b.callback_data) for b in row] for row in keyboard] == [
        [("Confirmar", "a"), ("Cancelar", "b")]
    ]


async def test_contesta_la_pulsacion_y_quita_los_botones():
    bot = RecordingBot()
    await AiogramApi(bot).close_buttons(button_update(1, 42, "a").callback_query)
    assert [name for name, _ in bot.calls] == ["answer_callback_query", "edit_message_reply_markup"]
    edit = bot.calls[1][1]
    assert (edit["chat_id"], edit["message_id"], edit["reply_markup"]) == (42, 1, None)


async def test_una_pulsacion_antigua_no_es_un_error():
    bot = RecordingBot(fail=True)
    await AiogramApi(bot).close_buttons(button_update(1, 42, "a").callback_query)
    assert len(bot.calls) == 2


def test_solo_se_piden_mensajes_y_pulsaciones():
    assert ALLOWED_UPDATES == ["message", "callback_query"]


async def test_reintenta_si_telegram_no_responde(monkeypatch):
    attempts = []
    connected = asyncio.Event()

    async def start_polling(self, *bots, **kwargs):
        attempts.append(kwargs)
        if len(attempts) < 3:
            raise TelegramNetworkError(method=GetMe(), message="sin red")
        connected.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(Dispatcher, "start_polling", start_polling)
    settings = Settings(telegram_mode="polling", telegram_bot_token=TOKEN)
    bot = TelegramBot(settings, sessions=None, retry_delay=0.01)
    assert bot.status == "stopped"

    await bot.start()
    await asyncio.wait_for(connected.wait(), timeout=5)
    assert len(attempts) == 3
    assert attempts[-1]["allowed_updates"] == ALLOWED_UPDATES
    assert attempts[-1]["handle_signals"] is False

    await bot.stop()
    assert bot.status == "stopped"


def test_el_bot_necesita_token():
    with pytest.raises(ValueError, match="TELEGRAM_BOT_TOKEN"):
        TelegramBot(Settings(), sessions=None)
