#!/usr/bin/env bash
# Copia de seguridad del entorno de desarrollo (paso 1.6).
#
# Guarda en un solo archivo cifrado (GPG, AES-256):
#   - Frappe: base de datos, ficheros públicos y privados y configuración del sitio;
#   - PostgreSQL del servicio (pg_dump en formato custom).
# Después comprueba que el archivo se descifra y contiene ambas partes, y borra las
# copias más antiguas que BACKUP_KEEP.
#
# Uso: make backup (con el entorno levantado). Lee BACKUP_DIR, BACKUP_PASSPHRASE,
# SITE_NAME y BACKUP_KEEP de .env. Se restaura con infrastructure/restore.sh.
# La copia de producción se diseña en la Etapa 10.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."

# Lee una variable de .env sin ejecutar el fichero.
env_value() { sed -n "s/^$1=//p" .env | tail -n 1; }

BACKUP_DIR=${BACKUP_DIR:-$(env_value BACKUP_DIR)}
BACKUP_KEEP=${BACKUP_KEEP:-$(env_value BACKUP_KEEP)}
BACKUP_KEEP=${BACKUP_KEEP:-14}
SITE_NAME=${SITE_NAME:-$(env_value SITE_NAME)}
PASSPHRASE=$(env_value BACKUP_PASSPHRASE)

fail() { echo "Error: $*" >&2; exit 1; }
[[ -n "$BACKUP_DIR" ]] || fail "falta BACKUP_DIR en .env"
[[ -n "$SITE_NAME" ]] || fail "falta SITE_NAME en .env"
[[ -n "$PASSPHRASE" ]] || fail "falta BACKUP_PASSPHRASE en .env"
[[ "$BACKUP_KEEP" =~ ^[1-9][0-9]*$ ]] || fail "BACKUP_KEEP debe ser un número mayor que 0"

stamp=$(date -u +%Y%m%dT%H%M%SZ)
work=$(mktemp -d)
remote_tmp="/tmp/telfrap-backup-$stamp"
cleanup() {
  rm -rf "$work"
  docker compose exec -T backend rm -rf "$remote_tmp" >/dev/null 2>&1 || true
}
trap cleanup EXIT

mkdir -p "$BACKUP_DIR"
out="$BACKUP_DIR/telfrap-$stamp.tar.gpg"

echo "Frappe ($SITE_NAME): base de datos y ficheros..."
docker compose exec -T backend \
  bench --site "$SITE_NAME" backup --with-files --backup-path "$remote_tmp" >/dev/null
# docker compose cp escribe el progreso en stderr: solo se muestra si falla.
if ! msg=$(docker compose cp "backend:$remote_tmp" "$work/frappe" 2>&1); then
  fail "no se pudo copiar la copia de Frappe: $msg"
fi

echo "PostgreSQL del servicio..."
docker compose exec -T postgres pg_dump -U telfrap -d telfrap --format=custom >"$work/postgres.dump"
[[ -s "$work/postgres.dump" ]] || fail "pg_dump no produjo datos"

echo "Cifrando..."
tar -C "$work" -cf - frappe postgres.dump |
  gpg --batch --yes --quiet --pinentry-mode loopback --passphrase-fd 3 \
    --symmetric --cipher-algo AES256 -o "$out.part" 3<<<"$PASSPHRASE"
mv "$out.part" "$out"

echo "Comprobando que se descifra..."
contents=$(gpg --batch --quiet --pinentry-mode loopback --passphrase-fd 3 \
  --decrypt "$out" 3<<<"$PASSPHRASE" | tar -tf -)
grep -q '^postgres.dump$' <<<"$contents" || fail "falta postgres.dump en $out"
grep -q '^frappe/.*-database\.sql\.gz$' <<<"$contents" || fail "falta la base de Frappe en $out"

# Retención: conserva las BACKUP_KEEP copias más recientes.
mapfile -t old < <(ls -1t "$BACKUP_DIR"/telfrap-*.tar.gpg | tail -n +"$((BACKUP_KEEP + 1))")
if ((${#old[@]})); then
  rm -f -- "${old[@]}"
  echo "Borradas ${#old[@]} copias antiguas (se conservan $BACKUP_KEEP)."
fi

echo "Copia lista: $out ($(du -h "$out" | cut -f1))"
