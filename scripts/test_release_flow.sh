#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scratch="$(mktemp -d)"
export SARHAD_DEPLOY_ENV=staging SARHAD_RELEASE_STATE_DIR="$scratch/state"
export SARHAD_ROLLBACK_SCHEMA_COMPATIBLE=yes
export RELEASE_REHEARSAL_LOG="$scratch/docker.log"
cat > "$scratch/docker" <<'SH'
#!/bin/sh
printf '%s\n' "$*" >> "$RELEASE_REHEARSAL_LOG"
SH
cat > "$scratch/python" <<'SH'
#!/bin/sh
test "$1" = scripts/smoke_deploy.py
SH
chmod +x "$scratch/docker" "$scratch/python"
export PATH="$scratch:$PATH"
image1="ghcr.io/jasur-abdulxaev/sarhad-lc-crm@sha256:$(printf '%064d' 1)"
image2="ghcr.io/jasur-abdulxaev/sarhad-lc-crm@sha256:$(printf '%064d' 2)"
bash scripts/deploy_release.sh deploy "$image1"
bash scripts/deploy_release.sh deploy "$image2"
test "$(cat "$SARHAD_RELEASE_STATE_DIR/staging.current")" = "$image2"
test "$(cat "$SARHAD_RELEASE_STATE_DIR/staging.previous")" = "$image1"
: > "$RELEASE_REHEARSAL_LOG"
bash scripts/rollback.sh
test "$(cat "$SARHAD_RELEASE_STATE_DIR/staging.current")" = "$image1"
! grep -q 'migrate\|up -d --wait --no-recreate db' "$RELEASE_REHEARSAL_LOG"
echo 'Release/rollback rehearsal PASS (local command substitutes)'
