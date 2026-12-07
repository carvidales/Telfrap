import logging
from contextlib import ExitStack
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import Settings
from app.db import create_engine, create_sessions
from app.main import create_app
from app.ops.health import database_ok
from tests.basedatos import TEST_DATABASE_URL

SERVICE_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def settings() -> Settings:
    return Settings(app_env="pruebas", postgres_host="nadie.invalid")


@pytest.fixture
def client_factory(settings):
    """Crea clientes HTTP con la comprobación de la base de datos sustituida."""
    with ExitStack() as stack:

        def make(db_ok: bool) -> TestClient:
            app = create_app(settings)
            app.dependency_overrides[database_ok] = lambda: db_ok
            return stack.enter_context(TestClient(app))

        yield make


@pytest.fixture(scope="session")
def schema():
    """La base de datos de prueba con todas las migraciones aplicadas."""
    with pytest.MonkeyPatch.context() as patch:
        # env.py lee la base de datos de DATABASE_URL, como el servicio.
        patch.setenv("DATABASE_URL", TEST_DATABASE_URL)
        command.upgrade(Config(str(SERVICE_DIR / "alembic.ini")), "head")


@pytest.fixture
async def sessions(schema):
    """Sesiones contra la base de datos de prueba, con las tablas vacías."""
    engine = create_engine(Settings(database_url=TEST_DATABASE_URL))
    async with engine.begin() as conn:
        await conn.execute(text("TRUNCATE telegram_updates, partners RESTART IDENTITY"))
    yield create_sessions(engine)
    await engine.dispose()


@pytest.fixture
def app_logs():
    """Registros de log del servicio emitidos durante la prueba."""
    records: list[logging.LogRecord] = []

    class Collector(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record)

    handler = Collector()
    logger = logging.getLogger("app")
    previous = logger.level
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    yield records
    logger.removeHandler(handler)
    logger.setLevel(previous)
