"""GET /health: responde si el servicio está vivo y llega a su base de datos.

Lo usan el healthcheck de Docker en desarrollo y, más adelante, el de Railway. Informa
además del estado del bot de Telegram, sin que este cambie el código de respuesta: si
Telegram no responde, reiniciar el servicio no lo arregla.
"""

import asyncio
import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app import __version__

logger = logging.getLogger(__name__)
router = APIRouter()

DB_TIMEOUT_SECONDS = 3


async def database_ok(request: Request) -> bool:
    engine: AsyncEngine = request.app.state.engine
    try:
        async with asyncio.timeout(DB_TIMEOUT_SECONDS), engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:  # cualquier fallo de conexión cuenta como caída
        # Solo el tipo de error: el mensaje puede incluir la dirección de la base de datos.
        logger.warning("La base de datos no responde", extra={"error": type(exc).__name__})
        return False
    return True


def telegram_status(request: Request) -> str:
    """off, starting, polling, error (sin conexión con Telegram; se reintenta) o stopped."""
    bot = request.app.state.telegram
    return "off" if bot is None else bot.status


@router.get("/health")
async def health(
    response: Response,
    db_ok: Annotated[bool, Depends(database_ok)],
    telegram: Annotated[str, Depends(telegram_status)],
) -> dict:
    if not db_ok:
        response.status_code = 503
    return {
        "status": "ok" if db_ok else "error",
        "database": "ok" if db_ok else "error",
        "telegram": telegram,
        "version": __version__,
    }
