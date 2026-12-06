import json
import logging
import sys

import pytest

from app.ops.logs import JsonFormatter, SkipHealthAccess, redact

# Valores inventados con el mismo formato que los reales.
BOT_TOKEN = "1234567890:AAH" + "x" * 32
OPENAI_KEY = "sk-proj-" + "a" * 40


def _record(msg, *args, **extra):
    record = logging.LogRecord("prueba", logging.INFO, __file__, 1, msg, args, None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_una_linea_json_con_campos_extra():
    line = JsonFormatter().format(_record("Hola %s", "mundo", partner_id=7))
    entry = json.loads(line)
    assert entry["msg"] == "Hola mundo"
    assert entry["level"] == "INFO"
    assert entry["logger"] == "prueba"
    assert entry["partner_id"] == 7
    assert entry["ts"].endswith("+00:00")
    assert "\n" not in line


def test_incluye_la_excepcion():
    try:
        raise ValueError("fallo")
    except ValueError:
        record = _record("Error")
        record.exc_info = sys.exc_info()
    entry = json.loads(JsonFormatter().format(record))
    assert "ValueError: fallo" in entry["exc"]


@pytest.mark.parametrize(
    ("texto", "secreto"),
    [
        (f"GET https://api.telegram.org/bot{BOT_TOKEN}/getMe", BOT_TOKEN),
        (f"token={BOT_TOKEN}", BOT_TOKEN),
        (f"clave {OPENAI_KEY}", OPENAI_KEY),
        ("Authorization: token abc123:def456", "abc123:def456"),
        ("postgresql+psycopg://telfrap:Sup3r/Secreto@postgres:5432/telfrap", "Sup3r/Secreto"),
    ],
)
def test_redact_oculta_secretos(texto, secreto):
    limpio = redact(texto)
    assert secreto not in limpio
    assert "[oculto]" in limpio


def test_redact_no_toca_texto_normal():
    texto = "Propuesta 42 confirmada a las 10:30 por el socio 3"
    assert redact(texto) == texto


def test_secretos_en_campos_extra_tambien_se_ocultan():
    line = JsonFormatter().format(_record("Llamada", url=f"https://x/bot{BOT_TOKEN}/getMe"))
    assert BOT_TOKEN not in line


def test_filtro_quita_health_del_log_de_accesos():
    filtro = SkipHealthAccess()
    health = _record('%s - "%s %s HTTP/%s" %d', "10.0.0.1:5", "GET", "/health", "1.1", 200)
    otra = _record('%s - "%s %s HTTP/%s" %d', "10.0.0.1:5", "GET", "/otra", "1.1", 200)
    assert filtro.filter(health) is False
    assert filtro.filter(otra) is True
