"""Tabla `partners`: los socios que pueden usar el asistente."""

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Partner(Base):
    """Un socio. Se le reconoce por su ID numérico de Telegram, nunca por su nombre visible.

    El enlace de invitación (§7) se guarda aquí mismo: como mucho hay uno pendiente por
    socio, y solo su hash, porque el código es una credencial.
    """

    __tablename__ = "partners"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    telegram_user_id: Mapped[int | None] = mapped_column(BigInteger, unique=True)
    active: Mapped[bool] = mapped_column(Boolean, server_default=true())
    invite_code_hash: Mapped[str | None] = mapped_column(Text, unique=True)
    invite_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    linked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deactivated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
