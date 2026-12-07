"""Aplicación FastAPI del servicio asistente."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.config import Settings, get_settings
from app.db import create_engine, create_sessions
from app.ops import health
from app.telegram.bot import TelegramBot

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    app.state.engine = create_engine(settings)
    app.state.sessions = create_sessions(app.state.engine)
    if settings.telegram_mode == "polling":
        app.state.telegram = TelegramBot(settings, app.state.sessions)
        await app.state.telegram.start()
    logger.info(
        "Servicio arrancado",
        extra={"env": settings.app_env, "version": __version__, "telegram": settings.telegram_mode},
    )
    try:
        yield
    finally:
        if app.state.telegram is not None:
            await app.state.telegram.stop()
        await app.state.engine.dispose()
        logger.info("Servicio detenido")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    # La documentación interactiva de la API solo en desarrollo.
    docs = settings.app_env == "desarrollo"
    app = FastAPI(
        title="Telfrap",
        version=__version__,
        lifespan=lifespan,
        docs_url="/docs" if docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if docs else None,
    )
    app.state.settings = settings
    app.state.telegram = None
    app.include_router(health.router)
    return app
