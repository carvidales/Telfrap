# Telfrap: CRM de inversores

CRM de inversores para tres socios: Frappe CRM como sistema de registro y un servicio propio
(FastAPI y PostgreSQL) para el asistente de Telegram. Solo datos ficticios.

## Estado
Etapa 2 (Telegram base) cerrada el 7 de diciembre de 2026: el bot de desarrollo recibe por
polling, reconoce a los socios dados de alta por enlace y responde a `/ayuda` y `/prueba`.
Todavía no lee ni escribe clientes. La Etapa 1 (entorno de desarrollo) se cerró el mismo día.
Lo siguiente es la Etapa 3, la configuración de Frappe CRM.
Detalle en `ETAPAS_DESARROLLO.md`. El código anterior se retiró y no forma parte del proyecto.

## Entorno de desarrollo
Corre en el servidor de desarrollo, accesible solo desde la red privada y por HTTP (§4.5 del plan).
Ensayo y producción irán en Railway.

### Requisitos
- Linux con Docker y Docker Compose v2, y el usuario en el grupo `docker`.
- `make`, `curl` y `gpg` (este último para las copias).
- Unos 1,5 GB de RAM libres (el entorno usa entre 700 y 800 MB) y 10 GB de disco para las imágenes.

No hace falta Python ni uv en el servidor: las pruebas y el bloqueo de dependencias se ejecutan en contenedores.

### Levantarlo desde cero
1. `cp .env.example .env` y rellenar `.env`:
   - `LAN_IP`: la IP privada del servidor (`ip -4 addr`). El CRM y el servicio solo escuchan en ella.
   - Contraseñas: generarlas al azar, por ejemplo con `openssl rand -hex 24`.
   - `BACKUP_DIR`: carpeta de las copias, fuera del repositorio.
   - Bot: `TELEGRAM_BOT_TOKEN` (de BotFather) y `TELEGRAM_MODE=polling`. Con `TELEGRAM_MODE=off`
     el entorno arranca sin bot.
2. `make up`. La primera vez descarga las imágenes (ocupan unos 8 GB) y crea el sitio de Frappe con la
   app `crm`: tarda unos minutos. Las siguientes veces arranca en unos 20 s.
3. Abrir `http://LAN_IP:CRM_PORT/login?redirect-to=/crm` desde cualquier equipo de la red y entrar
   como `Administrator` con `ADMIN_PASSWORD`. Sin sesión iniciada, `/crm` responde «Not Permitted».
4. Comprobar el servicio: `curl http://LAN_IP:BOT_PORT/health` responde
   `{"status":"ok","database":"ok","telegram":"polling",...}`.

### Comandos
| Comando | Qué hace |
|---|---|
| `make up` | Levanta o actualiza el entorno |
| `make down` | Lo para sin borrar datos |
| `make ps` | Estado de los contenedores |
| `make logs` | Sigue los logs; uno solo con `make logs s=service` |
| `make test` | ruff y pytest del servicio, con un PostgreSQL desechable |
| `make socios` | Socios del bot: `make socios a='lista'`; ver «Bot de Telegram» |
| `make backup` | Copia cifrada de Frappe y PostgreSQL en `BACKUP_DIR` |
| `make lock` | Actualiza `service/uv.lock` tras cambiar las dependencias |

`docker compose down -v` borra los volúmenes, es decir, todos los datos de Frappe y del servicio.

### Qué se levanta
| Servicio | Función | Publicado |
|---|---|---|
| `frontend` | nginx: web del CRM | `LAN_IP:CRM_PORT` |
| `backend`, `websocket`, `queue`, `scheduler` | Procesos de Frappe | no |
| `mariadb`, `redis-cache`, `redis-queue` | Base de datos, caché y colas de Frappe | no |
| `configurator`, `create-site` | Configuran Frappe y crean el sitio; terminan al acabar | no |
| `service` | Servicio asistente (FastAPI) | `LAN_IP:BOT_PORT` |
| `postgres` | Estado técnico del servicio | no |

Las versiones están fijadas en `compose.yml` y `service/Dockerfile`. Para actualizar una, se cambia
allí, se prueba primero en ensayo y se hace antes una copia (§4.6).

### Bot de Telegram
El servicio recibe los mensajes del bot de desarrollo por polling (`TELEGRAM_MODE=polling`), sin
abrir puertos. Solo puede haber una instancia en polling por bot: el mismo token no se usa en dos
sitios a la vez. `/health` dice su estado en `telegram`: `polling`, `starting`, `error` (sin
conexión con Telegram; se reintenta solo) u `off`.

El bot solo atiende a los socios dados de alta, en chats privados. A cualquier otra persona le da
siempre la misma respuesta, sin datos, y deja registrado el intento. En esta etapa responde a
`/ayuda` y a `/prueba` (botones Confirmar y Cancelar de prueba): no lee ni escribe en el CRM.

Los socios los gestiona el administrador técnico desde el servidor:

| Orden | Qué hace |
|---|---|
| `make socios` | Lista los socios y su estado |
| `make socios a='alta "Nombre"'` | Crea un socio |
| `make socios a='invitar ID'` | Enlace de invitación de un solo uso, válido 24 horas |
| `make socios a='baja ID'` | Quita el acceso al bot de inmediato |

Alta de un socio: `alta`, `invitar`, y el socio abre el enlace en su móvil y pulsa **Iniciar**.
Con `TELEGRAM_ADMIN_ID` en `.env` (el ID numérico de Telegram del administrador, que aparece en la
lista una vez vinculado), el administrador recibe un aviso de cada alta. La baja solo quita el
acceso al bot: el usuario del CRM se desactiva aparte.

### Copias de seguridad
- `make backup` guarda en un archivo cifrado con GPG la base de datos y los ficheros de Frappe y
  la base de datos del servicio. Después comprueba que se descifra y conserva las `BACKUP_KEEP`
  copias más recientes (14 por defecto). La clave es `BACKUP_PASSPHRASE`: sin ella no se recupera
  nada, así que conviene guardarla también fuera del servidor.
- Para restaurar, con el entorno levantado:
  `./infrastructure/restore.sh /ruta/telfrap-AAAAMMDDTHHMMSSZ.tar.gpg`.
  Sustituye los datos actuales por los de la copia y pide confirmación. Para el servicio mientras
  restaura su base de datos y lo arranca al terminar, con lo que se aplican las migraciones que le
  falten a la copia. Si la carga en PostgreSQL falla, esa base queda como estaba.
  Probado el 5 de diciembre de 2026: recuperó un cliente y una tabla borrados después de la copia.
  Probado el 7 de diciembre de 2026: una tabla creada después de la copia desaparece al restaurar,
  y una copia anterior a las migraciones de la Etapa 2 se restaura y el servicio las aplica al
  arrancar.
- La copia de producción se diseña en la Etapa 10.

### Seguridad en desarrollo
Las contraseñas viajan sin cifrar por la red local y el servidor no está endurecido. Es aceptable
solo porque no hay puertos abiertos en el router y todos los datos son ficticios (§4.5 y paso 1.5).

## Documentos
| Archivo | Contenido |
|---|---|
| `PLAN_DESARROLLO_FRAPPE_CRM.md` | Especificación (v2.4) |
| `ETAPAS_DESARROLLO.md` | Estado de cada etapa |
| `docs/decisiones/` | Fichas de decisión |
| `docs/api-frappe.md` | Comportamiento de la API de Frappe comprobado |
| `docs/viabilidad.md` | Resultados de la prueba de viabilidad (OpenAI y Telegram) |
| `docs/taller-socios.md` | Acta del taller de la Etapa 0, simulado sin los socios |
| `service/README.md` | Estructura del servicio asistente |
