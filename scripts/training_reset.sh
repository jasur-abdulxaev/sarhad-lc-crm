#!/usr/bin/env bash
set -eu
if [ "${ENV:-}" != training ]; then
  echo 'Training reset requires ENV=training.' >&2
  exit 2
fi
cd "$(dirname "$0")/.."
exec python scripts/training_reset.py
