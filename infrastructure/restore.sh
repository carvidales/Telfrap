#!/usr/bin/env bash
# Restaura en el entorno de desarrollo una copia hecha con `make backup` (paso 1.6).
#
# Sustituye los datos actuales de Frappe (base de datos y ficheros) y de PostgreSQL
# por los de la copia. Pide confirmación; con CONFIRMAR=si no pregunta.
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
cleanup() {
  rm -rf "$work"
  docker compose exec -T backend rm -rf "$remote_tmp" >/dev/null 2>&1 || true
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
docker compose exec -T postgres \
  pg_restore -U telfrap -d telfrap --clean --if-exists --single-transaction <"$work/postgres.dump"

echo "Restauración terminada."
