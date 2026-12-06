"""Configuración del servicio, leída solo de variables de entorno (§4.5).

En desarrollo las pone `compose.yml` a partir de `.env`; en Railway, las variables del
entorno. La base de datos se indica con `DATABASE_URL` (como la da Railway) o, si falta,
con las variables `POSTGRES_*`.
"""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, field_validator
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

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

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
