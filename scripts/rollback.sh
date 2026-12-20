#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${SARHAD_DEPLOY_ENV:?Set SARHAD_DEPLOY_ENV}"
: "${SARHAD_RELEASE_STATE_DIR:?Set SARHAD_RELEASE_STATE_DIR}"
case "$SARHAD_DEPLOY_ENV" in staging|production) ;; *) exit 2 ;; esac
if [[ "${SARHAD_ROLLBACK_SCHEMA_COMPATIBLE:-}" != yes ]]; then
  echo 'Confirm the previous image was verified against the current schema.' >&2
  exit 2
fi
read -r previous < "$SARHAD_RELEASE_STATE_DIR/$SARHAD_DEPLOY_ENV.previous"
exec bash scripts/deploy_release.sh rollback "$previous"
