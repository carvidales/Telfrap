"""Administración de los socios desde la línea de comandos.

    python -m app.auth lista
    python -m app.auth alta "Nombre del socio"
    python -m app.auth invitar <id>
    python -m app.auth baja <id>

En desarrollo se ejecuta dentro del contenedor: `docker compose exec service python -m
app.auth ...`. Lo usa el administrador técnico; los socios no tienen acceso.
"""

import argparse
import asyncio
import sys
from collections.abc import Awaitable, Callable

from app.auth import partners
from app.config import Settings
from app.db import Sessions, create_engine, create_sessions
from app.telegram.bot import fetch_bot_username

BotUsername = Callable[[], Awaitable[str | None]]


def _state(partner) -> str:
    if not partner.active:
        return "de baja"
    if partner.telegram_user_id is not None:
        return "vinculado"
    if partner.invite_code_hash is not None:
        return "invitado"
    return "sin vincular"


async def run(argv: list[str], sessions: Sessions, bot_username: BotUsername) -> int:
    """Ejecuta una orden. Devuelve el código de salida."""
    parser = argparse.ArgumentParser(prog="python -m app.auth", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("lista", help="muestra los socios y su estado")
    sub.add_parser("alta", help="crea un socio").add_argument("nombre")
    sub.add_parser("invitar", help="genera el enlace de invitación de un socio").add_argument(
        "id", type=int
    )
    sub.add_parser("baja", help="da de baja a un socio").add_argument("id", type=int)
    args = parser.parse_args(argv)

    async with sessions.begin() as session:
        if args.command == "lista":
            rows = await partners.list_all(session)
            if not rows:
                print("No hay socios.")
            for partner in rows:
                telegram = partner.telegram_user_id or "-"
                print(f"{partner.id}\t{partner.name}\t{_state(partner)}\tTelegram: {telegram}")
            return 0

        if args.command == "alta":
            partner = await partners.create(session, args.nombre.strip())
            print(f"Socio {partner.id} creado: {partner.name}")
            print(f"Para darle acceso: python -m app.auth invitar {partner.id}")
            return 0

        if args.command == "invitar":
            code = await partners.invite(session, args.id)
            if code is None:
                print(f"No existe el socio {args.id} o está de baja.", file=sys.stderr)
                return 1
            username = await bot_username()
            print("Enlace de un solo uso, válido 24 horas. Anula el enlace anterior del socio.")
            if username:
                print(f"https://t.me/{username}?start={code}")
            else:
                print(f"https://t.me/<bot>?start={code}")
                print("No se pudo consultar el nombre del bot: sustituye <bot> por su usuario.")
            return 0

        partner = await partners.deactivate(session, args.id)
        if partner is None:
            print(f"No existe el socio {args.id} o ya estaba de baja.", file=sys.stderr)
            return 1
        print(f"Socio {partner.id} ({partner.name}) dado de baja: ya no tiene acceso al bot.")
        print("Recuerda desactivar también su usuario en el CRM.")
        return 0


async def _main() -> int:
    settings = Settings()
    engine = create_engine(settings)

    try:
        return await run(
            sys.argv[1:], create_sessions(engine), lambda: fetch_bot_username(settings)
        )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    sys.exit(asyncio.run(_main()))
