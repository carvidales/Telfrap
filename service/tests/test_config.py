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


BOT_TOKEN = "123456:" + "A" * 35


def test_telegram_apagado_por_defecto():
    settings = Settings()
    assert settings.telegram_mode == "off"
    assert settings.telegram_bot_token is None
    assert settings.telegram_admin_id is None


def test_polling_necesita_token():
    with pytest.raises(ValidationError, match="TELEGRAM_BOT_TOKEN"):
        Settings(telegram_mode="polling")
    settings = Settings(telegram_mode="POLLING", telegram_bot_token=BOT_TOKEN)
    assert settings.telegram_mode == "polling"


def test_el_modo_webhook_todavia_no_existe():
    with pytest.raises(ValidationError):
        Settings(telegram_mode="webhook", telegram_bot_token=BOT_TOKEN)


def test_variables_de_telegram_vacias(monkeypatch):
    # compose.yml las pasa vacías cuando no están en .env.
    monkeypatch.setenv("TELEGRAM_MODE", "off")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "")
    monkeypatch.setenv("TELEGRAM_ADMIN_ID", "")
    settings = Settings()
    assert settings.telegram_bot_token is None
    assert settings.telegram_admin_id is None


def test_el_token_del_bot_no_se_muestra_en_repr(monkeypatch):
    monkeypatch.setenv("TELEGRAM_ADMIN_ID", "42")
    settings = Settings(telegram_mode="polling", telegram_bot_token=BOT_TOKEN)
    assert BOT_TOKEN not in repr(settings)
    assert settings.telegram_admin_id == 42
