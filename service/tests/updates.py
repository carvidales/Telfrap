"""Actualizaciones de Telegram simuladas y un doble de su API, para probar sin red."""

from aiogram.types import CallbackQuery, Update

from app.messages import OutboundMessage

DATE = 1796601600  # 2026-12-07T00:00:00Z
BOT_ID = 999


def _user(user_id: int, is_bot: bool = False) -> dict:
    return {"id": user_id, "is_bot": is_bot, "first_name": "Prueba"}


def message_update(
    update_id: int, user_id: int, *, chat_type: str = "private", is_bot: bool = False, **content
) -> Update:
    return Update.model_validate(
        {
            "update_id": update_id,
            "message": {
                "message_id": update_id,
                "date": DATE,
                "chat": {"id": user_id, "type": chat_type},
                "from": _user(user_id, is_bot),
                **content,
            },
        }
    )


def text_update(update_id: int, user_id: int, text: str, **kwargs) -> Update:
    return message_update(update_id, user_id, text=text, **kwargs)


def voice_update(update_id: int, user_id: int) -> Update:
    voice = {"file_id": "ABC", "file_unique_id": "abc", "duration": 3}
    return message_update(update_id, user_id, voice=voice)


def photo_update(update_id: int, user_id: int) -> Update:
    photo = [{"file_id": "F", "file_unique_id": "f", "width": 1, "height": 1}]
    return message_update(update_id, user_id, photo=photo)


def button_update(update_id: int, user_id: int, data: str, chat_type: str = "private") -> Update:
    return Update.model_validate(
        {
            "update_id": update_id,
            "callback_query": {
                "id": f"cb{update_id}",
                "from": _user(user_id),
                "chat_instance": "x",
                "data": data,
                "message": {
                    "message_id": 1,
                    "date": DATE,
                    "chat": {"id": user_id, "type": chat_type},
                    "from": _user(BOT_ID, is_bot=True),
                    "text": "Propuesta",
                },
            },
        }
    )


class FakeApi:
    """Doble de la API de Telegram: anota lo que se enviaría."""

    def __init__(self, failing: set[str] | None = None) -> None:
        self.sent: list[OutboundMessage] = []
        self.closed: list[str] = []
        self._failing = failing or set()

    async def send(self, message: OutboundMessage) -> None:
        if message.conversation_id in self._failing:
            raise RuntimeError("envío fallido")
        self.sent.append(message)

    async def close_buttons(self, callback: CallbackQuery) -> None:
        self.closed.append(callback.id)

    def texts(self, conversation_id: int | None = None) -> list[str]:
        return [
            m.text
            for m in self.sent
            if conversation_id is None or m.conversation_id == str(conversation_id)
        ]
