"""Pruebas contra PostgreSQL real: migraciones y /health conectado."""

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app.config import Settings
from app.main import create_app
from app.models import Base
from tests.basedatos import TEST_DATABASE_URL, needs_database
from tests.conftest import SERVICE_DIR

pytestmark = needs_database


@pytest.fixture
def alembic_config(monkeypatch):
    # env.py lee la base de datos de DATABASE_URL, como el servicio.
    monkeypatch.setenv("DATABASE_URL", TEST_DATABASE_URL)
    return Config(str(SERVICE_DIR / "alembic.ini"))


@pytest.fixture
def engine():
    engine = create_engine(Settings(database_url=TEST_DATABASE_URL).database())
    yield engine
    engine.dispose()


def _timezone(engine) -> str:
    with engine.connect() as conn:
        return conn.execute(text("SHOW timezone")).scalar_one()


def _tables(engine) -> set[str]:
    return set(inspect(engine).get_table_names()) - {"alembic_version"}


def test_migraciones_suben_bajan_y_vuelven_a_subir(alembic_config, engine):
    command.upgrade(alembic_config, "head")
    assert _timezone(engine) == "UTC"
    assert _tables(engine) == {"telegram_updates", "partners"}
    command.downgrade(alembic_config, "base")
    assert _tables(engine) == set()
    command.upgrade(alembic_config, "head")
    assert _timezone(engine) == "UTC"
    assert _tables(engine) == {"telegram_updates", "partners"}


def test_una_sola_cabeza_de_migraciones(alembic_config):
    from alembic.script import ScriptDirectory

    assert len(ScriptDirectory.from_config(alembic_config).get_heads()) == 1


def test_los_modelos_coinciden_con_las_migraciones(alembic_config, engine):
    command.upgrade(alembic_config, "head")
    with engine.connect() as conn:
        differences = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert differences == []


def test_update_id_y_cuenta_de_telegram_son_unicos(alembic_config, engine):
    command.upgrade(alembic_config, "head")
    inspector = inspect(engine)
    assert inspector.get_pk_constraint("telegram_updates")["constrained_columns"] == ["update_id"]
    unique = {tuple(c["column_names"]) for c in inspector.get_unique_constraints("partners")}
    assert unique == {("telegram_user_id",), ("invite_code_hash",)}


def test_health_con_base_de_datos_real():
    app = create_app(Settings(app_env="pruebas", database_url=TEST_DATABASE_URL))
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"
