"""Todas las tablas del servicio, reunidas para Alembic y para las pruebas."""

from app.auth.models import Partner
from app.db import Base
from app.telegram.models import TelegramUpdate

__all__ = ["Base", "Partner", "TelegramUpdate"]
