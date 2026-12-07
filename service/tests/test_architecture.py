"""La lógica del asistente no depende de Telegram (§1): WhatsApp llegará después."""

from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"

# Módulos comunes a todos los canales: no pueden conocer el adaptador de Telegram.
CHANNEL_INDEPENDENT = [
    "assistant.py",
    "messages.py",
    "auth/models.py",
    "auth/partners.py",
    "commands/basic.py",
]


def test_solo_el_adaptador_de_telegram_usa_aiogram():
    offenders = [
        str(path.relative_to(APP))
        for path in APP.rglob("*.py")
        if "telegram" not in path.relative_to(APP).parts and "aiogram" in path.read_text()
    ]
    assert offenders == []


def test_la_logica_comun_no_importa_el_adaptador_de_telegram():
    offenders = [name for name in CHANNEL_INDEPENDENT if "app.telegram" in (APP / name).read_text()]
    assert offenders == []
