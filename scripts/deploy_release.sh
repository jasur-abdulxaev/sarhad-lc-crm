#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
environment="${SARHAD_DEPLOY_ENV:?Set SARHAD_DEPLOY_ENV}"
case "$environment" in staging|production) ;; *) exit 2 ;; esac
mode="${1:?Specify deploy, rollback or recover}"
case "$mode" in deploy|rollback|recover) ;; *) exit 2 ;; esac
state="${SARHAD_RELEASE_STATE_DIR:?Set a persistent release state directory}"
umask 077
mkdir -p "$state"
exec 9>"$state/$environment.lock"
flock -n 9
case "$mode" in
  deploy) image="${2:?Supply the immutable image digest}" ;;
  rollback|recover)
    if [[ "${SARHAD_ROLLBACK_SCHEMA_COMPATIBLE:-}" != yes ]]; then
      echo 'Confirm the target image was verified against the current schema.' >&2
      exit 2
    fi
    pointer=previous
    if [[ "$mode" == recover ]]; then pointer=current; fi
    if ! read -r image < "$state/$environment.$pointer"; then
      echo "Verified release pointer missing: $pointer" >&2
      exit 2
    fi
    ;;
esac
if [[ ! "$image" =~ ^ghcr\.io/jasur-abdulxaev/sarhad-lc-crm@sha256:[0-9a-f]{64}$ ]]; then
  echo 'The reviewed Sarhad image digest is required.' >&2
  exit 2
fi
export SARHAD_IMAGE="$image"
compose=(docker compose -p "sarhad-$environment" -f deploy/docker-compose.prod.yml)
"${compose[@]}" config --quiet
"${compose[@]}" pull app
if [[ "$mode" == deploy ]]; then
  "${compose[@]}" up -d --wait --no-recreate db
  "${compose[@]}" run --rm -T migrate
fi
"${compose[@]}" up -d --wait --no-deps app
"${compose[@]}" up -d --wait --no-deps proxy
python scripts/smoke_deploy.py
if [[ "$mode" != recover ]] && { [[ ! -s "$state/$environment.current" ]] || [[ "$(cat "$state/$environment.current")" != "$image" ]]; }; then
  if [[ -s "$state/$environment.current" ]]; then
    cp "$state/$environment.current" "$state/$environment.previous"
  fi
  printf '%s\n' "$image" > "$state/$environment.next"
  mv "$state/$environment.next" "$state/$environment.current"
fi
printf 'Verified %s %s (%s)\n' "$environment" "$mode" "$image"
