"""Lógica del asistente, común a todos los canales (§5.3).

Recibe un mensaje normalizado y devuelve los mensajes que hay que enviar. No conoce
Telegram: el adaptador de cada canal hace la traducción en los dos sentidos.
"""

import logging
import re
from dataclasses import dataclass
from typing import Literal

from app.auth import partners
from app.auth.models import Partner
from app.commands import basic
from app.db import Sessions
from app.messages import InboundMessage, OutboundMessage

logger = logging.getLogger(__name__)

# La misma respuesta para cualquiera que no sea un socio activo: no da ningún dato (T01).
GENERIC_REPLY = "Este bot es privado. Si eres socio, pide tu enlace de acceso al administrador."

# Al abrir el enlace de invitación, el canal envía "/start <código>".
_INVITATION = re.compile(r"^/start(?:@\w+)?\s+(\S+)\s*$")


@dataclass(frozen=True)
class Result:
    # handled: mensaje de un socio; linked: alta completada; unauthorized: remitente
    # desconocido o dado de baja.
    outcome: Literal["handled", "linked", "unauthorized"]
    messages: list[OutboundMessage]


class Assistant:
    def __init__(self, sessions: Sessions, admin_conversation_id: str | None = None) -> None:
        self._sessions = sessions
        # Conversación del administrador técnico, que recibe el aviso de cada alta.
        self._admin_conversation_id = admin_conversation_id

    async def handle(self, message: InboundMessage) -> Result:
        async with self._sessions.begin() as session:
            code = _invitation_code(message)
            linked = None
            if code is not None:
                linked = await partners.redeem(
                    session, message.channel, message.sender_channel_id, code
                )
            partner = linked or await partners.find_active(
                session, message.channel, message.sender_channel_id
            )

        if linked is not None:
            return self._welcome(message, linked)
        if partner is None:
            # Queda registrado el intento, sin el contenido del mensaje.
            logger.warning(
                "Mensaje de un remitente no autorizado",
                extra={
                    "channel": message.channel,
                    "sender": message.sender_channel_id,
                    "event_id": message.event_id,
                },
            )
            reply = OutboundMessage(conversation_id=message.conversation_id, text=GENERIC_REPLY)
            return Result("unauthorized", [reply])
        return Result("handled", basic.respond(partner, message))

    def _welcome(self, message: InboundMessage, partner: Partner) -> Result:
        logger.info(
            "Alta completada: socio vinculado",
            extra={"partner_id": partner.id, "channel": message.channel},
        )
        messages = [
            OutboundMessage(
                conversation_id=message.conversation_id,
                text=f"Hola, {partner.name}. Ya tienes acceso al asistente.\n\n{basic.HELP}",
            )
        ]
        admin = self._admin_conversation_id
        if admin is not None and admin != message.conversation_id:
            text = f"Alta completada: {partner.name} ha vinculado su cuenta de {message.channel}."
            messages.append(OutboundMessage(conversation_id=admin, text=text))
        return Result("linked", messages)


def _invitation_code(message: InboundMessage) -> str | None:
    if message.type != "text" or message.text is None:
        return None
    match = _INVITATION.match(message.text)
    return match.group(1) if match else None
