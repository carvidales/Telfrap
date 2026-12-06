import pytest
from pydantic import ValidationError

from app.config import Settings


def test_url_desde_variables_postgres_escapa_la_contrasena():
    settings = Settings(
        postgres_host="postgres",
        postgres_user="telfrap",
        postgres_password="a/b@c:d",
        postgres_db="telfrap",
    )
    url = settings.database()
    assert url.drivername == "postgresql+psycopg"
    assert url.host == "postgres"
    assert url.password == "a/b@c:d"
    assert "a/b@c:d" not in url.render_as_string(hide_password=True)


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+asyncpg"])
def test_database_url_de_railway_usa_psycopg(scheme):
    settings = Settings(database_url=f"{scheme}://u:secreto@db.internal:5432/railway")
    url = settings.database()
    assert url.drivername == "postgresql+psycopg"
    assert (url.host, url.port, url.database, url.password) == (
        "db.internal",
        5432,
        "railway",
        "secreto",
    )


def test_database_url_no_se_muestra_en_repr():
    settings = Settings(database_url="postgresql://u:secreto@db/x", postgres_password="otro")
    assert "secreto" not in repr(settings)
    assert "otro" not in repr(settings)


def test_nivel_de_log_en_minusculas():
    assert Settings(log_level="debug").log_level == "DEBUG"


def test_entorno_desconocido_falla():
    with pytest.raises(ValidationError):
        Settings(app_env="staging")


def test_lee_variables_de_entorno(monkeypatch):
    monkeypatch.setenv("APP_ENV", "ensayo")
    monkeypatch.setenv("PORT", "9123")
    settings = Settings()
    assert settings.app_env == "ensayo"
    assert settings.port == 9123
