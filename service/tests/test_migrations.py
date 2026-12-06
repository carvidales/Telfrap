"""Pruebas contra PostgreSQL real: migraciones y /health conectado."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.config import Settings
from app.main import create_app
from tests.basedatos import TEST_DATABASE_URL, needs_database

pytestmark = needs_database

SERVICE_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture
def alembic_config(monkeypatch):
    # env.py lee la base de datos de DATABASE_URL, como el servicio.
    monkeypatch.setenv("DATABASE_URL", TEST_DATABASE_URL)
    return Config(str(SERVICE_DIR / "alembic.ini"))


def _timezone() -> str:
    engine = create_engine(Settings(database_url=TEST_DATABASE_URL).database())
    try:
        with engine.connect() as conn:
            return conn.execute(text("SHOW timezone")).scalar_one()
    finally:
        engine.dispose()


def test_migraciones_suben_bajan_y_vuelven_a_subir(alembic_config):
    command.upgrade(alembic_config, "head")
    assert _timezone() == "UTC"
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")
    assert _timezone() == "UTC"


def test_una_sola_cabeza_de_migraciones(alembic_config):
    from alembic.script import ScriptDirectory

    assert len(ScriptDirectory.from_config(alembic_config).get_heads()) == 1


def test_health_con_base_de_datos_real():
    app = create_app(Settings(app_env="pruebas", database_url=TEST_DATABASE_URL))
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"
