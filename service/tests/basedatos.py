import os

import pytest

# Base de datos desechable para las pruebas de integración: la pone `make test`
# (postgres-test en compose.yml) y el CI. Sin ella, esas pruebas se saltan.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")

needs_database = pytest.mark.skipif(
    not TEST_DATABASE_URL, reason="sin TEST_DATABASE_URL no hay base de datos de prueba"
)
