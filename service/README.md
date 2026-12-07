# Servicio asistente

FastAPI con PostgreSQL: el bot de Telegram, la IA y el resumen diario (§5.2 del plan).
Hasta la Etapa 2 tiene el armazón (`/health`, configuración por variables de entorno,
migraciones con Alembic y logs en JSON) y el bot conectado: recibe, reconoce a los socios y
responde, sin leer ni escribir clientes.

## Recorrido de un mensaje
1. `app/telegram/` recibe la actualización por polling, la anota en `telegram_updates` (una
   sola vez por `update_id`) y la traduce al contrato común.
2. `app/assistant.py` identifica al remitente y decide la respuesta. No conoce Telegram.
3. `app/telegram/` envía la respuesta.

## Estructura
- `app/config.py`: variables de entorno que lee el servicio.
- `app/messages.py`: contrato de mensaje normalizado (§7.3), el mismo para todos los canales.
  Respecto al ejemplo del plan añade el tipo `button` con su dato en `payload`, y el tipo
  `other` para el contenido que no se atiende.
- `app/assistant.py`: lógica común a todos los canales: invitación, identidad y respuesta.
- `app/auth/`: socios, enlaces de invitación y bajas. `python -m app.auth` es la herramienta
  del administrador (`make socios` en desarrollo).
- `app/commands/`: comandos sin IA. Por ahora `/ayuda` y `/prueba`.
- `app/telegram/`: adaptador de Telegram. Es el único sitio que usa aiogram.
- `app/models.py`: reúne todas las tablas, para Alembic y las pruebas.
- `app/ops/`: salud del servicio y logs.
- `alembic/versions/`: migraciones; se aplican solas al arrancar el contenedor (`start.sh`).

## Reglas
- La lógica común no importa `app.telegram` ni aiogram: lo comprueba `tests/test_architecture.py`.
- Las pruebas no se conectan nunca con Telegram: usan actualizaciones simuladas
  (`tests/updates.py`).
- Los logs y `telegram_updates` no guardan el contenido de los mensajes.
- Solo una instancia en polling por bot.

Cómo levantarlo y probarlo: `README.md` de la raíz.
