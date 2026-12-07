"""Comandos de la Etapa 2: la ayuda y una prueba de los botones.

Ninguno lee ni escribe en el CRM. Los comandos de §7.2 llegan con la Etapa 5.
"""

from app.auth.models import Partner
from app.messages import Button, InboundMessage, OutboundMessage

# Menú de comandos que se publica en cada canal: (comando, descripción).
MENU = [
    ("ayuda", "Qué puedo hacer"),
    ("prueba", "Probar los botones Confirmar y Cancelar"),
]

HELP = (
    "Soy el asistente del CRM de inversores.\n\n"
    "De momento solo estoy conectado: todavía no leo ni escribo clientes.\n\n"
    "/ayuda: esta ayuda\n"
    "/prueba: probar los botones Confirmar y Cancelar"
)
TEST_PROPOSAL = (
    "Propuesta de prueba\n\n"
    "No cambia nada en el CRM: sirve para comprobar que los botones funcionan."
)
TEST_CONFIRMED = "Confirmado. Era una prueba: no se ha escrito nada en el CRM."
TEST_CANCELLED = "Cancelado. No se ha escrito nada."
UNKNOWN_BUTTON = "Ese botón ya no está disponible."
UNKNOWN_COMMAND = "No conozco ese comando. Escribe /ayuda para ver los que hay."
NOT_YET = (
    "Todavía no entiendo mensajes libres ni notas de voz. Escribe /ayuda para ver qué puedo hacer."
)

CONFIRM = "prueba:confirmar"
CANCEL = "prueba:cancelar"


def command_name(text: str | None) -> str | None:
    """El comando de un texto: "/ayuda@bot algo" -> "ayuda". None si no es un comando."""
    if not text or not text.startswith("/"):
        return None
    first = text.split(maxsplit=1)[0]
    return first[1:].split("@", 1)[0].lower() or None


def respond(partner: Partner, message: InboundMessage) -> list[OutboundMessage]:
    """Respuesta a un mensaje de un socio activo."""

    def reply(text: str, buttons: list[list[Button]] | None = None) -> list[OutboundMessage]:
        return [
            OutboundMessage(
                conversation_id=message.conversation_id, text=text, buttons=buttons or []
            )
        ]

    if message.type == "button":
        if message.payload == CONFIRM:
            return reply(TEST_CONFIRMED)
        if message.payload == CANCEL:
            return reply(TEST_CANCELLED)
        return reply(UNKNOWN_BUTTON)

    command = command_name(message.text) if message.type == "text" else None
    if command in ("ayuda", "start", "help"):
        return reply(HELP)
    if command == "prueba":
        buttons = [
            [Button(label="Confirmar", payload=CONFIRM), Button(label="Cancelar", payload=CANCEL)]
        ]
        return reply(TEST_PROPOSAL, buttons)
    if command is not None:
        return reply(UNKNOWN_COMMAND)
    return reply(NOT_YET)
