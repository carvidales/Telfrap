"""Configuración del servicio, leída solo de variables de entorno (§4.5).

En desarrollo las pone `compose.yml` a partir de `.env`; en Railway, las variables del
entorno. La base de datos se indica con `DATABASE_URL` (como la da Railway) o, si falta,
con las variables `POSTGRES_*`.
"""

from functools import lru_cache
from typing import Literal, Self

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings
from sqlalchemy.engine import URL, make_url

DRIVER = "postgresql+psycopg"


class Settings(BaseSettings):
    app_env: Literal["desarrollo", "ensayo", "produccion", "pruebas"] = "desarrollo"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    port: int = 8000

    database_url: SecretStr | None = None
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "telfrap"
    postgres_password: SecretStr = SecretStr("")
    postgres_db: str = "telfrap"

    # Telegram (§4.5). `off` no arranca el bot; `polling` es el modo de desarrollo.
    # El modo webhook, para ensayo y producción, llega con el paso 5.1.
    telegram_mode: Literal["off", "polling"] = "off"
    telegram_bot_token: SecretStr | None = None
    # ID de Telegram del administrador técnico: recibe el aviso de cada alta (§7).
    telegram_admin_id: int | None = None

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @field_validator("telegram_mode", mode="before")
    @classmethod
    def _lower(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value

    @field_validator("telegram_bot_token", "telegram_admin_id", mode="before")
    @classmethod
    def _empty_is_none(cls, value: object) -> object:
        # compose.yml pasa la variable vacía cuando no está en .env.
        return None if value == "" else value

    @model_validator(mode="after")
    def _polling_needs_token(self) -> Self:
        if self.telegram_mode == "polling" and self.telegram_bot_token is None:
            raise ValueError("TELEGRAM_MODE=polling necesita TELEGRAM_BOT_TOKEN")
        return self

    def database(self) -> URL:
        """URL de SQLAlchemy con el driver psycopg 3, que sirve para async y para Alembic."""
        if self.database_url is not None:
            return make_url(self.database_url.get_secret_value()).set(drivername=DRIVER)
        # URL.create escapa la contraseña, aunque tenga caracteres como @ o /.
        return URL.create(
            DRIVER,
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
