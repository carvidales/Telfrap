# Servicio asistente

FastAPI con PostgreSQL: el bot de Telegram, la IA y el resumen diario (§5.2 del plan).
Por ahora es el esqueleto de la Etapa 1: `/health`, configuración por variables de entorno,
migraciones con Alembic y logs en JSON.

- `app/config.py`: variables de entorno que lee el servicio.
- `app/ops/`: salud del servicio y logs.
- `alembic/versions/`: migraciones; se aplican solas al arrancar el contenedor (`start.sh`).

Cómo levantarlo y probarlo: `README.md` de la raíz.
