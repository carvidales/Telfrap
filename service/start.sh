#!/bin/sh
# Arranque del contenedor: aplica las migraciones pendientes y lanza el servicio.
set -e
alembic upgrade head
exec python -m app
