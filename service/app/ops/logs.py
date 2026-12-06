"""Logs estructurados en JSON, una línea por evento.

Los logs nunca llevan tokens, audio ni fichas de clientes (CLAUDE.md, §10). Lo primero
depende de no registrar esos datos; como red de seguridad, `redact` tapa los secretos
con formato reconocible antes de escribir cada línea.
"""

import json
import logging
import re
import sys
from datetime import UTC, datetime

REDACTED = "[oculto]"

_SECRETS = [
    # Token de bot de Telegram, también dentro de URL como .../bot<token>/getMe.
    (re.compile(r"(?<![0-9])[0-9]{6,12}:[A-Za-z0-9_-]{30,}"), REDACTED),
    # Claves de OpenAI.
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), REDACTED),
    # Cabecera de Frappe: Authorization: token <clave>:<secreto>.
    (re.compile(r"(?i)\b(token)\s+[A-Za-z0-9]+:[A-Za-z0-9]+"), rf"\1 {REDACTED}"),
    # Contraseña dentro de una URL: esquema://usuario:contraseña@servidor.
    (re.compile(r"(\b[a-z][a-z0-9+.-]*://[^:/@\s\"]+:)[^@\s\"]+@"), rf"\1{REDACTED}@"),
]

# Atributos que trae todo LogRecord; el resto son campos añadidos con extra={...}.
# color_message lo añade uvicorn: es el mismo mensaje con códigos de color.
_STANDARD = set(vars(logging.LogRecord("", 0, "", 0, "", None, None))) | {
    "message",
    "taskName",
    "color_message",
}


def redact(text: str) -> str:
    for pattern, replacement in _SECRETS:
        text = pattern.sub(replacement, text)
    return text


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key, value in vars(record).items():
            if key not in _STANDARD and not key.startswith("_"):
                entry[key] = value
        if record.exc_info:
            entry["exc"] = self.formatException(record.exc_info)
        return redact(json.dumps(entry, ensure_ascii=False, default=str))


class SkipHealthAccess(logging.Filter):
    """Quita del log de accesos las consultas a /health, que llegan cada 30 s."""

    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        return not (isinstance(args, tuple) and len(args) >= 3 and args[2] == "/health")


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    # uvicorn escribe por el log raíz, con el mismo formato.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger.propagate = True
    access = logging.getLogger("uvicorn.access")
    access.filters[:] = [SkipHealthAccess()]
