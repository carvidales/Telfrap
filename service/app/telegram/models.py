"""Tabla `telegram_updates`: las actualizaciones de Telegram ya recibidas (§7.6)."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class TelegramUpdate(Base):
    """Una fila por `update_id`. No guarda el contenido del mensaje.

    La clave primaria hace de restricción única: si Telegram reenvía una actualización,
    o si el servicio se reinicia antes de confirmarla, no se procesa dos veces.
    """

    __tablename__ = "telegram_updates"

    update_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    kind: Mapped[str] = mapped_column(Text)  # message, callback_query...
    sender_id: Mapped[int | None] = mapped_column(BigInteger)  # ID de Telegram del remitente
    # handled, linked, unauthorized, ignored o error; vacío mientras se procesa.
    outcome: Mapped[str | None] = mapped_column(Text)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
