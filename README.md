# Telfrap: CRM de inversores

CRM de inversores para tres socios: Frappe CRM como sistema de registro y un servicio propio
(FastAPI y PostgreSQL) para el asistente de Telegram. Solo datos ficticios.

## Estado
Etapa 1 (entorno de desarrollo): el entorno se levanta con un comando. El servicio es por ahora
un esqueleto: responde en `/health` y aplica las migraciones; el bot llega en la Etapa 2.
Detalle en `ETAPAS_DESARROLLO.md`. El código anterior se retiró y no forma parte del proyecto.

## Entorno de desarrollo
Corre en el servidor de desarrollo, accesible solo desde la red privada y por HTTP (§4.5 del plan).
Ensayo y producción irán en Railway.

### Requisitos
- Linux con Docker y Docker Compose v2, y el usuario en el grupo `docker`.
- `make`, `curl` y `gpg` (este último para las copias).
- Unos 1,5 GB de RAM libres (el entorno usa unos 600 MB en reposo) y 10 GB de disco para las imágenes.

No hace falta Python ni uv en el servidor: las pruebas y el bloqueo de dependencias se ejecutan en contenedores.

### Levantarlo desde cero
1. `cp .env.example .env` y rellenar `.env`:
   - `LAN_IP`: la IP privada del servidor (`ip -4 addr`). El CRM y el servicio solo escuchan en ella.
   - Contraseñas: generarlas al azar, por ejemplo con `openssl rand -hex 24`.
   - `BACKUP_DIR`: carpeta de las copias, fuera del repositorio.
2. `make up`. La primera vez descarga las imágenes (ocupan unos 8 GB) y crea el sitio de Frappe con la
   app `crm`: tarda unos minutos. Las siguientes veces arranca en unos 20 s.
3. Abrir `http://LAN_IP:CRM_PORT/crm` desde cualquier equipo de la red y entrar como
   `Administrator` con `ADMIN_PASSWORD`.
4. Comprobar el servicio: `curl http://LAN_IP:BOT_PORT/health` responde
   `{"status":"ok","database":"ok",...}`.

### Comandos
| Comando | Qué hace |
|---|---|
| `make up` | Levanta o actualiza el entorno |
| `make down` | Lo para sin borrar datos |
| `make ps` | Estado de los contenedores |
| `make logs` | Sigue los logs; uno solo con `make logs s=service` |
| `make test` | ruff y pytest del servicio, con un PostgreSQL desechable |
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

### Copias de seguridad
- `make backup` guarda en un archivo cifrado con GPG la base de datos y los ficheros de Frappe y
  la base de datos del servicio. Después comprueba que se descifra y conserva las `BACKUP_KEEP`
  copias más recientes (14 por defecto). La clave es `BACKUP_PASSPHRASE`: sin ella no se recupera
  nada, así que conviene guardarla también fuera del servidor.
- Para restaurar, con el entorno levantado:
  `./infrastructure/restore.sh /ruta/telfrap-AAAAMMDDTHHMMSSZ.tar.gpg`.
  Sustituye los datos actuales por los de la copia y pide confirmación. Probado el 5 de diciembre
  de 2026: recuperó un cliente y una tabla borrados después de la copia.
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
