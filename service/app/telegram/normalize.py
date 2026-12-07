"""Traduce las actualizaciones de Telegram al contrato común (§7.3)."""

from datetime import UTC, datetime

from aiogram.types import CallbackQuery, Message, Update

from app.messages import InboundMessage

PRIVATE = "private"


def normalize(update: Update) -> InboundMessage | None:
    """Devuelve el mensaje normalizado, o None si la actualización no se atiende.

    Solo se atienden mensajes y pulsaciones de botón de personas en chats privados.
    """
    if update.message is not None:
        return _from_message(update.update_id, update.message)
    if update.callback_query is not None:
        return _from_callback(update.update_id, update.callback_query)
    return None


def sender_id(update: Update) -> int | None:
    """ID de Telegram de quien envía la actualización, para dejar registro de ella."""
    event = update.message or update.callback_query
    user = getattr(event, "from_user", None)
    return user.id if user is not None else None


def kind(update: Update) -> str:
    """Tipo de actualización: message, callback_query... u other si no se reconoce."""
    if update.message is not None:
        return "message"
    if update.callback_query is not None:
        return "callback_query"
    return "other"


def _from_message(update_id: int, message: Message) -> InboundMessage | None:
    user = message.from_user
    if user is None or user.is_bot or message.chat.type != PRIVATE:
        return None
    common = {
        "event_id": f"telegram:update:{update_id}",
        "channel": "telegram",
        "sender_channel_id": str(user.id),
        "conversation_id": str(message.chat.id),
        "received_at": message.date,
    }
    if message.text is not None:
        return InboundMessage(type="text", text=message.text, **common)
    if message.voice is not None:
        audio_ref = f"telegram:file:{message.voice.file_id}"
        return InboundMessage(type="voice", audio_ref=audio_ref, **common)
    return InboundMessage(type="other", **common)


def _from_callback(update_id: int, callback: CallbackQuery) -> InboundMessage | None:
    user = callback.from_user
    message = callback.message
    if user.is_bot or message is None or message.chat.type != PRIVATE:
        return None
    return InboundMessage(
        event_id=f"telegram:update:{update_id}",
        channel="telegram",
        sender_channel_id=str(user.id),
        conversation_id=str(message.chat.id),
        type="button",
        payload=callback.data,
        # La pulsación no trae fecha: se usa la de recepción.
        received_at=datetime.now(UTC),
    )
