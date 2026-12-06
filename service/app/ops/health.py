"""GET /health: responde si el servicio está vivo y llega a su base de datos.

Lo usan el healthcheck de Docker en desarrollo y, más adelante, el de Railway.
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


@router.get("/health")
async def health(response: Response, db_ok: Annotated[bool, Depends(database_ok)]) -> dict:
    if not db_ok:
        response.status_code = 503
    return {
        "status": "ok" if db_ok else "error",
        "database": "ok" if db_ok else "error",
        "version": __version__,
    }
