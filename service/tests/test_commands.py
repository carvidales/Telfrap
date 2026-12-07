"""Comandos de la Etapa 2: ayuda y botones de prueba (paso 2.4). No tocan el CRM."""

from datetime import UTC, datetime

import pytest

from app.auth.models import Partner
from app.commands import basic
from app.messages import InboundMessage

PARTNER = Partner(id=1, name="Usuario de prueba 1", telegram_user_id=42, active=True)


def inbound(type_: str = "text", text: str | None = None, payload: str | None = None):
    return InboundMessage(
        event_id="telegram:update:1",
        channel="telegram",
        sender_channel_id="42",
        conversation_id="42",
        type=type_,
        text=text,
        payload=payload,
        received_at=datetime(2026, 12, 7, tzinfo=UTC),
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("/ayuda", "ayuda"),
        ("/AYUDA", "ayuda"),
        ("/ayuda@telfrap_bot", "ayuda"),
        ("/buscar Javier Martínez", "buscar"),
        ("hola", None),
        ("", None),
        (None, None),
        ("/", None),
    ],
)
def test_nombre_del_comando(text, expected):
    assert basic.command_name(text) == expected


@pytest.mark.parametrize("text", ["/ayuda", "/start", "/help", "/ayuda@telfrap_bot"])
def test_ayuda(text):
    (reply,) = basic.respond(PARTNER, inbound(text=text))
    assert reply.text == basic.HELP
    assert reply.conversation_id == "42"
    assert reply.buttons == []


def test_la_ayuda_solo_anuncia_comandos_que_existen():
    for name, _description in basic.MENU:
        assert f"/{name}" in basic.HELP
        (reply,) = basic.respond(PARTNER, inbound(text=f"/{name}"))
        assert reply.text != basic.UNKNOWN_COMMAND


def test_prueba_muestra_confirmar_y_cancelar():
    (reply,) = basic.respond(PARTNER, inbound(text="/prueba"))
    assert reply.text == basic.TEST_PROPOSAL
    assert [[b.label for b in row] for row in reply.buttons] == [["Confirmar", "Cancelar"]]
    assert [[b.payload for b in row] for row in reply.buttons] == [[basic.CONFIRM, basic.CANCEL]]


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        (basic.CONFIRM, basic.TEST_CONFIRMED),
        (basic.CANCEL, basic.TEST_CANCELLED),
        ("otra:cosa", basic.UNKNOWN_BUTTON),
        (None, basic.UNKNOWN_BUTTON),
    ],
)
def test_botones(payload, expected):
    (reply,) = basic.respond(PARTNER, inbound("button", payload=payload))
    assert reply.text == expected
    assert reply.buttons == []


def test_comando_desconocido():
    (reply,) = basic.respond(PARTNER, inbound(text="/buscar Javier Martínez"))
    assert reply.text == basic.UNKNOWN_COMMAND


@pytest.mark.parametrize(("type_", "text"), [("text", "hola"), ("voice", None), ("other", None)])
def test_texto_libre_y_voz_todavia_no(type_, text):
    (reply,) = basic.respond(PARTNER, inbound(type_, text=text))
    assert reply.text == basic.NOT_YET
