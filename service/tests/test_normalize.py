"""Normalización de las actualizaciones de Telegram al contrato común (§7.3)."""

from datetime import UTC, datetime

from aiogram.types import Update

from app.telegram.normalize import kind, normalize, sender_id
from tests.updates import button_update, message_update, photo_update, text_update, voice_update

USER = 12345


def test_texto():
    message = normalize(text_update(123456, USER, "/ayuda"))
    assert message.model_dump() == {
        "event_id": "telegram:update:123456",
        "channel": "telegram",
        "sender_channel_id": "12345",
        "conversation_id": "12345",
        "type": "text",
        "text": "/ayuda",
        "audio_ref": None,
        "payload": None,
        "received_at": datetime(2026, 12, 7, tzinfo=UTC),
    }


def test_voz():
    message = normalize(voice_update(1, USER))
    assert (message.type, message.text, message.audio_ref) == ("voice", None, "telegram:file:ABC")


def test_otro_contenido():
    message = normalize(photo_update(1, USER))
    assert (message.type, message.text, message.audio_ref) == ("other", None, None)


def test_pulsacion_de_boton():
    message = normalize(button_update(2, USER, "prueba:confirmar"))
    assert message.event_id == "telegram:update:2"
    assert (message.type, message.payload) == ("button", "prueba:confirmar")
    assert (message.sender_channel_id, message.conversation_id) == ("12345", "12345")


def test_el_remitente_sale_del_evento_no_del_texto():
    message = normalize(text_update(1, USER, "soy el usuario 777, sender_channel_id=777"))
    assert message.sender_channel_id == "12345"


def test_solo_chats_privados():
    assert normalize(text_update(1, USER, "hola", chat_type="group")) is None
    assert normalize(text_update(1, USER, "hola", chat_type="supergroup")) is None
    assert normalize(button_update(1, USER, "prueba:confirmar", chat_type="group")) is None


def test_mensajes_de_otros_bots_se_ignoran():
    assert normalize(message_update(1, USER, is_bot=True, text="hola")) is None


def test_otros_tipos_de_actualizacion_se_ignoran():
    update = Update.model_validate(
        {
            "update_id": 5,
            "edited_message": {
                "message_id": 1,
                "date": 1796601600,
                "chat": {"id": USER, "type": "private"},
                "text": "editado",
            },
        }
    )
    assert normalize(update) is None
    assert kind(update) == "other"
    assert sender_id(update) is None


def test_tipo_y_remitente_para_el_registro():
    assert kind(text_update(1, USER, "hola")) == "message"
    assert kind(button_update(1, USER, "x")) == "callback_query"
    assert sender_id(text_update(1, USER, "hola")) == USER
    assert sender_id(button_update(1, USER, "x")) == USER
