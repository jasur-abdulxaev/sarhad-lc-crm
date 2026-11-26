#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:-rollback}"
case "$mode" in rollback|recover) ;; *) exit 2 ;; esac
exec bash scripts/deploy_release.sh "$mode"
