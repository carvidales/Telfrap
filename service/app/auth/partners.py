"""Operaciones sobre los socios: identidad, invitaciones y bajas.

No dependen del canal: reciben el canal y el identificador del remitente tal como
llegan en el mensaje normalizado.
"""

import hashlib
import logging
import secrets
from datetime import timedelta

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import Partner

logger = logging.getLogger(__name__)

INVITE_TTL = timedelta(hours=24)


def _hash(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


def _channel_column(channel: str):
    if channel == "telegram":
        return Partner.telegram_user_id
    raise ValueError(f"Canal desconocido: {channel}")


def _channel_id(sender_channel_id: str) -> int | None:
    try:
        return int(sender_channel_id)
    except ValueError:
        return None


async def find_active(
    session: AsyncSession, channel: str, sender_channel_id: str
) -> Partner | None:
    """El socio activo vinculado a ese remitente, si lo hay. Se consulta en cada mensaje,
    así que una baja tiene efecto inmediato (T24)."""
    channel_id = _channel_id(sender_channel_id)
    if channel_id is None:
        return None
    stmt = select(Partner).where(_channel_column(channel) == channel_id, Partner.active)
    return (await session.execute(stmt)).scalar_one_or_none()


async def create(session: AsyncSession, name: str) -> Partner:
    partner = Partner(name=name)
    session.add(partner)
    await session.flush()
    return partner


async def get(session: AsyncSession, partner_id: int) -> Partner | None:
    return await session.get(Partner, partner_id)


async def list_all(session: AsyncSession) -> list[Partner]:
    return list((await session.execute(select(Partner).order_by(Partner.id))).scalars())


async def invite(session: AsyncSession, partner_id: int) -> str | None:
    """Genera un código de invitación de un solo uso que caduca a las 24 horas.

    Sustituye al código anterior del socio, si lo tenía. Devuelve None si el socio no
    existe o está de baja. El código solo se conoce aquí: en la base queda su hash.
    """
    code = secrets.token_urlsafe(24)
    stmt = (
        update(Partner)
        .where(Partner.id == partner_id, Partner.active)
        .values(invite_code_hash=_hash(code), invite_expires_at=func.now() + INVITE_TTL)
        .returning(Partner.id)
    )
    found = (await session.execute(stmt)).scalar_one_or_none()
    return code if found is not None else None


async def redeem(
    session: AsyncSession, channel: str, sender_channel_id: str, code: str
) -> Partner | None:
    """Vincula al remitente con el socio del código y anula el código.

    Es una sola sentencia: aunque el enlace se abra dos veces a la vez, solo una lo
    consigue. Devuelve None si el código no existe, ha caducado o ya se usó, o si ese
    remitente ya está vinculado a otro socio.
    """
    channel_id = _channel_id(sender_channel_id)
    if channel_id is None:
        return None
    stmt = (
        update(Partner)
        .where(
            Partner.invite_code_hash == _hash(code),
            Partner.invite_expires_at > func.now(),
            Partner.active,
        )
        .values(
            {
                _channel_column(channel): channel_id,
                Partner.invite_code_hash: None,
                Partner.invite_expires_at: None,
                Partner.linked_at: func.now(),
            }
        )
        .returning(Partner)
    )
    try:
        async with session.begin_nested():
            return (await session.execute(stmt)).scalar_one_or_none()
    except IntegrityError:
        logger.warning(
            "Invitación rechazada: el remitente ya está vinculado a otro socio",
            extra={"channel": channel, "sender": sender_channel_id},
        )
        return None


async def deactivate(session: AsyncSession, partner_id: int) -> Partner | None:
    """Da de baja al socio: pierde el acceso al asistente de inmediato (T24).

    Se desvincula su cuenta del canal y se anula su invitación pendiente. La fila se
    conserva. La baja en el CRM (su usuario de Frappe) se hace aparte.
    """
    stmt = (
        update(Partner)
        .where(Partner.id == partner_id, Partner.active)
        .values(
            active=False,
            telegram_user_id=None,
            invite_code_hash=None,
            invite_expires_at=None,
            deactivated_at=func.now(),
        )
        .returning(Partner)
    )
    return (await session.execute(stmt)).scalar_one_or_none()
