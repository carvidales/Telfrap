"""Aplicación FastAPI del servicio asistente."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.config import Settings, get_settings
from app.db import create_engine
from app.ops import health

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    app.state.engine = create_engine(settings)
    logger.info("Servicio arrancado", extra={"env": settings.app_env, "version": __version__})
    try:
        yield
    finally:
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
    app.include_router(health.router)
    return app
