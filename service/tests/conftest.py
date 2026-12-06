from contextlib import ExitStack

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.ops.health import database_ok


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
