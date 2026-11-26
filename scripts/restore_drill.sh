#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exec python scripts/backup_archive.py restore "$@"
