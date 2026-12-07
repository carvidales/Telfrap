"""Socios: alta por enlace de invitación y baja inmediata (paso 2.3, T24)."""

import asyncio

import pytest
from sqlalchemy import text

from app.assistant import GENERIC_REPLY, Assistant
from app.auth import partners
from app.auth.__main__ import run
from app.commands import basic
from app.telegram.receiver import TelegramReceiver
from tests.basedatos import needs_database
from tests.updates import FakeApi, button_update, text_update

pytestmark = [needs_database, pytest.mark.anyio]

ADMIN = 1000
ANA = 42
LUIS = 43


@pytest.fixture
def api():
    return FakeApi()


@pytest.fixture
def receiver(sessions, api):
    return TelegramReceiver(sessions, Assistant(sessions, admin_conversation_id=str(ADMIN)), api)


async def new_partner(sessions, name: str, invited: bool = True) -> tuple[int, str | None]:
    async with sessions.begin() as session:
        partner = await partners.create(session, name)
        code = await partners.invite(session, partner.id) if invited else None
        return partner.id, code


async def load(sessions, partner_id: int):
    async with sessions() as session:
        return await partners.get(session, partner_id)


async def test_alta_por_enlace(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")

    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))

    (welcome,) = api.texts(ANA)
    assert welcome.startswith("Hola, Ana Ficticia.")
    assert api.texts(ADMIN) == ["Alta completada: Ana Ficticia ha vinculado su cuenta de telegram."]
    partner = await load(sessions, partner_id)
    assert partner.telegram_user_id == ANA
    assert partner.linked_at is not None
    assert (partner.invite_code_hash, partner.invite_expires_at) == (None, None)

    await receiver.handle_update(text_update(2, ANA, "/ayuda"))
    assert api.texts(ANA)[-1] == basic.HELP


async def test_el_codigo_no_se_guarda_en_claro(sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    partner = await load(sessions, partner_id)
    assert len(code) >= 32
    assert code not in partner.invite_code_hash
    assert len(partner.invite_code_hash) == 64


async def test_el_enlace_es_de_un_solo_uso(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))
    await receiver.handle_update(text_update(2, LUIS, f"/start {code}"))

    assert api.texts(LUIS) == [GENERIC_REPLY]
    assert (await load(sessions, partner_id)).telegram_user_id == ANA


async def test_dos_aperturas_simultaneas_del_enlace(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    await asyncio.gather(
        receiver.handle_update(text_update(1, ANA, f"/start {code}")),
        receiver.handle_update(text_update(2, LUIS, f"/start {code}")),
    )
    replies = api.texts(ANA) + api.texts(LUIS)
    assert sorted(reply == GENERIC_REPLY for reply in replies) == [False, True]
    assert (await load(sessions, partner_id)).telegram_user_id in (ANA, LUIS)


async def test_enlace_caducado(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    async with sessions.begin() as session:
        await session.execute(
            text("UPDATE partners SET invite_expires_at = now() - interval '1 minute'")
        )
    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))

    assert api.texts(ANA) == [GENERIC_REPLY]
    assert (await load(sessions, partner_id)).telegram_user_id is None


async def test_el_enlace_caduca_a_las_24_horas(sessions):
    partner_id, _code = await new_partner(sessions, "Ana Ficticia")
    async with sessions() as session:
        hours = await session.scalar(
            text("SELECT extract(epoch FROM invite_expires_at - now()) / 3600 FROM partners")
        )
    assert 23.9 < float(hours) <= 24


async def test_codigo_inventado(receiver, api, sessions):
    await new_partner(sessions, "Ana Ficticia")
    await receiver.handle_update(text_update(1, ANA, "/start codigo-inventado"))
    assert api.texts(ANA) == [GENERIC_REPLY]
    assert api.texts(ADMIN) == []


async def test_una_invitacion_nueva_anula_la_anterior(receiver, api, sessions):
    partner_id, old = await new_partner(sessions, "Ana Ficticia")
    async with sessions.begin() as session:
        new = await partners.invite(session, partner_id)

    await receiver.handle_update(text_update(1, ANA, f"/start {old}"))
    assert api.texts(ANA) == [GENERIC_REPLY]

    await receiver.handle_update(text_update(2, ANA, f"/start {new}"))
    assert (await load(sessions, partner_id)).telegram_user_id == ANA


async def test_una_cuenta_no_se_vincula_a_dos_socios(receiver, api, sessions):
    ana_id, ana_code = await new_partner(sessions, "Ana Ficticia")
    luis_id, luis_code = await new_partner(sessions, "Luis Ficticio")
    await receiver.handle_update(text_update(1, ANA, f"/start {ana_code}"))

    # La cuenta de Ana abre el enlace de Luis: sigue siendo Ana y el enlace no se gasta.
    await receiver.handle_update(text_update(2, ANA, f"/start {luis_code}"))
    assert api.texts(ANA)[-1] == basic.HELP
    assert (await load(sessions, ana_id)).telegram_user_id == ANA
    assert (await load(sessions, luis_id)).telegram_user_id is None

    await receiver.handle_update(text_update(3, LUIS, f"/start {luis_code}"))
    assert (await load(sessions, luis_id)).telegram_user_id == LUIS


async def test_t24_la_baja_quita_el_acceso_de_inmediato(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))
    await receiver.handle_update(text_update(2, ANA, "/prueba"))
    assert api.texts(ANA)[-1] == basic.TEST_PROPOSAL

    async with sessions.begin() as session:
        assert await partners.deactivate(session, partner_id) is not None

    # Ni los mensajes ni los botones que ya tenía en pantalla funcionan.
    await receiver.handle_update(text_update(3, ANA, "/ayuda"))
    await receiver.handle_update(button_update(4, ANA, basic.CONFIRM))
    assert api.texts(ANA)[-2:] == [GENERIC_REPLY, GENERIC_REPLY]

    partner = await load(sessions, partner_id)
    assert (partner.active, partner.telegram_user_id) == (False, None)
    assert partner.deactivated_at is not None


async def test_la_baja_anula_la_invitacion_pendiente(receiver, api, sessions):
    partner_id, code = await new_partner(sessions, "Ana Ficticia")
    async with sessions.begin() as session:
        await partners.deactivate(session, partner_id)
        assert await partners.invite(session, partner_id) is None
        assert await partners.deactivate(session, partner_id) is None

    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))
    assert api.texts(ANA) == [GENERIC_REPLY]


async def test_sin_administrador_no_hay_aviso(sessions, api):
    receiver = TelegramReceiver(sessions, Assistant(sessions), api)
    _partner_id, code = await new_partner(sessions, "Ana Ficticia")
    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))
    assert len(api.sent) == 1


async def test_el_administrador_no_se_avisa_a_si_mismo(receiver, api, sessions):
    _partner_id, code = await new_partner(sessions, "Administrador de prueba")
    await receiver.handle_update(text_update(1, ADMIN, f"/start {code}"))
    assert len(api.texts(ADMIN)) == 1


async def test_un_aviso_fallido_no_estropea_el_alta(sessions):
    api = FakeApi(failing={str(ADMIN)})
    receiver = TelegramReceiver(sessions, Assistant(sessions, str(ADMIN)), api)
    partner_id, code = await new_partner(sessions, "Ana Ficticia")

    await receiver.handle_update(text_update(1, ANA, f"/start {code}"))

    assert len(api.texts(ANA)) == 1
    assert api.texts(ANA)[0].startswith("Hola, Ana Ficticia.")
    assert (await load(sessions, partner_id)).telegram_user_id == ANA


async def test_ordenes_de_administracion(sessions, capsys):
    async def bot_username():
        return "telfrap_dev_bot"

    assert await run(["lista"], sessions, bot_username) == 0
    assert "No hay socios." in capsys.readouterr().out

    assert await run(["alta", "Ana Ficticia"], sessions, bot_username) == 0
    assert "Socio 1 creado: Ana Ficticia" in capsys.readouterr().out

    assert await run(["invitar", "1"], sessions, bot_username) == 0
    link = next(
        line for line in capsys.readouterr().out.splitlines() if line.startswith("https://")
    )
    assert link.startswith("https://t.me/telfrap_dev_bot?start=")
    code = link.split("start=", 1)[1]
    async with sessions.begin() as session:
        assert await partners.redeem(session, "telegram", str(ANA), code) is not None

    assert await run(["lista"], sessions, bot_username) == 0
    assert "1\tAna Ficticia\tvinculado\tTelegram: 42" in capsys.readouterr().out

    assert await run(["baja", "1"], sessions, bot_username) == 0
    assert await run(["lista"], sessions, bot_username) == 0
    assert "1\tAna Ficticia\tde baja\tTelegram: -" in capsys.readouterr().out

    assert await run(["invitar", "1"], sessions, bot_username) == 1
    assert await run(["baja", "99"], sessions, bot_username) == 1
    assert "No existe el socio 99" in capsys.readouterr().err


async def test_invitar_sin_poder_consultar_el_bot(sessions, capsys):
    async def bot_username():
        return None

    await run(["alta", "Ana Ficticia"], sessions, bot_username)
    assert await run(["invitar", "1"], sessions, bot_username) == 0
    assert "https://t.me/<bot>?start=" in capsys.readouterr().out
