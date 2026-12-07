"""Contrato de mensaje normalizado (§7.3): lo que entra y sale del asistente.

Cada canal tiene un adaptador que traduce sus mensajes a `InboundMessage` y envía los
`OutboundMessage` de respuesta. El resto del servicio no sabe nada de Telegram, así que
el adaptador de WhatsApp (Etapa 11) solo tendrá que producir este mismo formato.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class InboundMessage(BaseModel):
    """Un mensaje o una pulsación de botón de un usuario, en un chat privado."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    event_id: str  # "telegram:update:<update_id>"
    channel: Literal["telegram"]
    # Sale del evento auténtico del canal, nunca del texto del mensaje.
    sender_channel_id: str
    conversation_id: str
    # `button` es la pulsación de un botón; `other`, cualquier contenido que no se atiende
    # (fotos, documentos, ubicaciones...).
    type: Literal["text", "voice", "button", "other"]
    text: str | None = None
    audio_ref: str | None = None  # "telegram:file:<file_id>"
    payload: str | None = None  # dato del botón pulsado
    received_at: datetime


class Button(BaseModel):
    model_config = ConfigDict(frozen=True)

    label: str
    payload: str


class OutboundMessage(BaseModel):
    """Un mensaje de texto del asistente, con botones opcionales (una lista por fila)."""

    model_config = ConfigDict(frozen=True)

    conversation_id: str
    text: str
    buttons: list[list[Button]] = []
