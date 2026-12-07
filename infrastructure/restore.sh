#!/usr/bin/env bash
# Restaura en el entorno de desarrollo una copia hecha con `make backup` (paso 1.6).
#
# Sustituye los datos actuales de Frappe (base de datos y ficheros) y de PostgreSQL
# por los de la copia. Pide confirmación; con CONFIRMAR=si no pregunta.
# Para el servicio mientras restaura su base de datos y lo vuelve a arrancar: al
# arrancar aplica las migraciones que le falten a la copia.
#
# Uso: ./infrastructure/restore.sh /ruta/telfrap-AAAAMMDDTHHMMSSZ.tar.gpg
# El entorno tiene que estar levantado (make up).
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."

env_value() { sed -n "s/^$1=//p" .env | tail -n 1; }
fail() { echo "Error: $*" >&2; exit 1; }

file=${1:-}
[[ -f "$file" ]] || fail "uso: $0 <copia.tar.gpg>"
SITE_NAME=${SITE_NAME:-$(env_value SITE_NAME)}
PASSPHRASE=$(env_value BACKUP_PASSPHRASE)
DB_ROOT_PASSWORD=$(env_value DB_ROOT_PASSWORD)
[[ -n "$SITE_NAME" && -n "$PASSPHRASE" && -n "$DB_ROOT_PASSWORD" ]] ||
  fail "faltan SITE_NAME, BACKUP_PASSPHRASE o DB_ROOT_PASSWORD en .env"

echo "Se sustituirán los datos de $SITE_NAME y del servicio por los de $(basename "$file")."
if [[ "${CONFIRMAR:-}" != "si" ]]; then
  read -r -p "Escribe si para seguir: " answer
  [[ "$answer" == "si" ]] || fail "cancelado"
fi

work=$(mktemp -d)
remote_tmp="/tmp/telfrap-restore-$$"
service_stopped=""
cleanup() {
  rm -rf "$work"
  docker compose exec -T backend rm -rf "$remote_tmp" >/dev/null 2>&1 || true
  # Si la restauración falló con el servicio parado, se vuelve a arrancar.
  if [[ -n "$service_stopped" ]]; then
    docker compose start service >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

echo "Descifrando..."
gpg --batch --quiet --pinentry-mode loopback --passphrase-fd 3 \
  --decrypt "$file" 3<<<"$PASSPHRASE" | tar -xf - -C "$work"

# Nombre del único fichero de Frappe que acaba en $1 (y no en $2, si se da).
one() {
  local f matches=()
  for f in "$work"/frappe/*"$1"; do
    [[ -f "$f" ]] || continue
    [[ -n "${2:-}" && "$f" == *"$2" ]] && continue
    matches+=("$f")
  done
  [[ ${#matches[@]} -eq 1 ]] || fail "la copia no tiene un único *$1"
  basename "${matches[0]}"
}
db=$(one -database.sql.gz)
public=$(one -files.tar -private-files.tar)
private=$(one -private-files.tar)
[[ -s "$work/postgres.dump" ]] || fail "la copia no tiene postgres.dump"

echo "Frappe ($SITE_NAME)..."
if ! msg=$(docker compose cp "$work/frappe" "backend:$remote_tmp" 2>&1); then
  fail "no se pudo copiar la copia al contenedor: $msg"
fi
docker compose exec -T backend bench --site "$SITE_NAME" restore "$remote_tmp/$db" \
  --with-public-files "$remote_tmp/$public" \
  --with-private-files "$remote_tmp/$private" \
  --db-root-username root --db-root-password "$DB_ROOT_PASSWORD" >/dev/null
docker compose exec -T backend bench --site "$SITE_NAME" clear-cache

echo "PostgreSQL del servicio..."
# pg_restore --clean solo borra lo que está en la copia: una tabla creada después
# seguiría ahí con alembic_version retrasado y la siguiente migración fallaría. Por eso
# se vacía el esquema public (el único que usa el servicio) y se carga la copia en una
# sola transacción: si algo falla, la base queda como estaba. No se recrea la base de
# datos para conservar sus ajustes (zona horaria UTC, migración 0001).
docker compose exec -T postgres pg_restore -f - <"$work/postgres.dump" >"$work/postgres.sql"

# Con el servicio parado, para que no escriba durante la restauración.
if ! msg=$(docker compose stop service 2>&1); then
  fail "no se pudo parar el servicio: $msg"
fi
service_stopped=1
{
  cat <<'SQL'
SET client_min_messages = warning;
DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public AUTHORIZATION pg_database_owner;
GRANT USAGE ON SCHEMA public TO PUBLIC;
COMMENT ON SCHEMA public IS 'standard public schema';
SQL
  cat "$work/postgres.sql"
} | docker compose exec -T postgres \
  psql -X -q -U telfrap -d telfrap -v ON_ERROR_STOP=1 --single-transaction >/dev/null ||
  fail "no se pudo restaurar la base del servicio; queda como estaba"

# Al arrancar, el servicio aplica las migraciones que le falten a la copia.
service_stopped=""
if ! msg=$(docker compose up -d --no-deps --no-recreate --no-build --wait service 2>&1); then
  fail "el servicio no arrancó tras restaurar (make logs s=service): $msg"
fi

echo "Restauración terminada."
