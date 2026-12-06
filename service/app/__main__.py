"""Arranque: `python -m app`. Escucha en el puerto PORT (8000 por defecto; Railway lo fija)."""

import uvicorn

from app.config import get_settings
from app.main import create_app
from app.ops.logs import configure_logging


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    uvicorn.run(
        create_app(settings),
        host="0.0.0.0",  # noqa: S104 - dentro del contenedor; compose publica solo en la IP privada
        port=settings.port,
        log_config=None,
        server_header=False,
    )


if __name__ == "__main__":
    main()
