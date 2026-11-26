#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${ENV:-}" != test || -n "${DOCKER_HOST:-}" || -n "${DOCKER_TLS_VERIFY:-}" ]]; then
  echo 'Local drill requires ENV=test and a local Docker context.' >&2
  exit 2
fi
case "$(docker context inspect --format '{{.Endpoints.docker.Host}}')" in
  unix://*|npipe://*) ;;
  *) echo 'Local Docker engine required.' >&2; exit 2 ;;
esac

secret() { python -c 'import secrets; print(secrets.token_hex(24))'; }
export MSYS_NO_PATHCONV=1
name="r41-dr-$(secret | cut -c1-8)"
src="$name-source"
dst="$name-target"
s3="$name-minio"
source_db="sarhad_bench_$(secret | cut -c1-12)"
image=sarhad-backup:drill
export POSTGRES_PASSWORD="$(secret)" DJANGO_SECRET_KEY="$(secret)"
export MINIO_ROOT_USER="sarhad-$(secret | cut -c1-8)" MINIO_ROOT_PASSWORD="$(secret)"
export SARHAD_DRILL_USERNAME=drill-admin SARHAD_DRILL_PASSWORD="$(secret)"
export PGPASSWORD="$POSTGRES_PASSWORD" RESTORE_PGPASSWORD="$POSTGRES_PASSWORD"
export RCLONE_CONFIG_OFFSITE_ACCESS_KEY_ID="$MINIO_ROOT_USER"
export RCLONE_CONFIG_OFFSITE_SECRET_ACCESS_KEY="$MINIO_ROOT_PASSWORD"
export RCLONE_CONFIG_OFFSITE_ENDPOINT="http://$s3:9000"

docker build -f deploy/Dockerfile.backup -t "$image" .
docker build --platform linux/amd64 -f deploy/Dockerfile.minio-test -t sarhad-minio:drill .
docker network create --internal "$name" >/dev/null
trap 'docker stop "$s3" "$dst" "$src" >/dev/null 2>&1 || true' EXIT
for host in "$src" "$dst"; do
  docker run -d --network "$name" --name "$host" -e POSTGRES_PASSWORD -e POSTGRES_USER=drill_owner \
    -e "POSTGRES_DB=$source_db" postgres:18.7 >/dev/null
  for (( n=0; n<45; n++ )); do
    if docker exec "$host" pg_isready -h 127.0.0.1 -d "$source_db" -U drill_owner >/dev/null; then break; fi
    sleep 1
  done
  docker exec "$host" pg_isready -h 127.0.0.1 -d "$source_db" -U drill_owner >/dev/null
done
docker run -d --network "$name" --name "$s3" -e MINIO_ROOT_USER -e MINIO_ROOT_PASSWORD sarhad-minio:drill >/dev/null

common=(--network "$name" -e "PGHOST=$src" -e PGUSER=drill_owner -e "PGDATABASE=$source_db"
  -e PGPASSWORD -e DJANGO_SECRET_KEY -e DJANGO_DEBUG=1 -e SARHAD_DRILL_USERNAME -e SARHAD_DRILL_PASSWORD)
docker run --rm "${common[@]}" --entrypoint python "$image" manage.py migrate --noinput
docker run --rm "${common[@]}" -e SARHAD_ISOLATED_DB_KIND=bench --entrypoint python "$image" \
  manage.py shell -c 'from scripts.benchmark_core import main; main()'
docker run --rm "${common[@]}" --entrypoint python "$image" manage.py shell -c \
  "import os; from accounts.models import User; User.objects.create_user(username=os.environ['SARHAD_DRILL_USERNAME'],password=os.environ['SARHAD_DRILL_PASSWORD'],role=User.Role.ADMIN,must_change_password=False)"

docker exec -i "$src" psql -X -U drill_owner -d "$source_db" -v ON_ERROR_STOP=1 <<'SQL'
\getenv password POSTGRES_PASSWORD
SET log_min_error_statement = 'panic';
CREATE ROLE drill_backup LOGIN PASSWORD :'password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT USAGE ON SCHEMA public TO drill_backup;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO drill_backup;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO drill_backup;
SQL

offsite=(-e RCLONE_CONFIG_OFFSITE_TYPE=s3 -e RCLONE_CONFIG_OFFSITE_PROVIDER=Minio
  -e RCLONE_CONFIG_OFFSITE_ENDPOINT -e RCLONE_CONFIG_OFFSITE_ACCESS_KEY_ID -e RCLONE_CONFIG_OFFSITE_SECRET_ACCESS_KEY)
docker run --rm "${common[@]}" "${offsite[@]}" --entrypoint rclone "$image" mkdir offsite:local-drill

keys="$name-keys"
docker volume create "$keys" >/dev/null
BACKUP_AGE_RECIPIENT="$(docker run --rm --user 0 -v "$keys:/keys" --entrypoint sh "$image" -ec \
  'age-keygen -o /keys/drill.age 2>/dev/null; chown 10001:10001 /keys/drill.age; age-keygen -y /keys/drill.age')"
export BACKUP_AGE_RECIPIENT
archive=(--read-only --cap-drop ALL --security-opt no-new-privileges --tmpfs /scratch:rw,noexec,nosuid,nodev,mode=1777,size=1g -e BACKUP_REMOTE=offsite:local-drill/nightly)
docker run --rm "${common[@]}" "${offsite[@]}" "${archive[@]}" -e BACKUP_AGE_RECIPIENT -e PGUSER=drill_backup "$image" backup
restore=(-e SARHAD_RESTORE_ENV=test -e "RESTORE_PGHOST=$dst" -e RESTORE_PGUSER=drill_owner
  -e RESTORE_PGPASSWORD -e RESTORE_AGE_IDENTITY_FILE=/keys/drill.age -v "$keys:/keys:ro")
docker run --rm "${common[@]}" "${offsite[@]}" "${archive[@]}" "${restore[@]}" "$image" restore
