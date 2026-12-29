#!/bin/sh
# Collect only what the Worker needs into $1 (default: ./build). Run from the repository root.
set -eu
out=${1:-build}
rm -rf "$out"; mkdir -p "$out/src" "$out/public"
cp cloudflare/worker/pyproject.toml cloudflare/worker/package.json cloudflare/worker/wrangler.jsonc "$out/"
cp cloudflare/worker/src/index.py "$out/src/"
for app in accounts academics billing cloudflare config gamification portal reporting templates; do cp -r "$app" "$out/src/"; done
mkdir -p "$out/src/static"; cp -r static/gifts "$out/src/static/"  # read by RewardForm
rm -rf "$out/src/cloudflare/worker" "$out/src/cloudflare/backends/local"
for app in accounts academics billing gamification portal reporting; do rm -rf "$out/src/$app/migrations"; done
find "$out/src" \( -name 'test*.py' -o -name '__pycache__' \) -prune -exec rm -rf {} +
SARHAD_DB=durable DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only DJANGO_STATIC_ROOT="$(cd "$out" && pwd)/public/static" \
  python manage.py collectstatic --noinput -v0
# Every name holds a mark of the content, so a phone may keep the file and never ask again.
printf '/static/*\n  Cache-Control: public, max-age=31536000, immutable\n' > "$out/public/_headers"
mkdir "$out/src/staticfiles"; cp "$out/public/static/staticfiles.json" "$out/src/staticfiles/"
# Without this list every page answers 500, so the bundle itself is asked for one file.
(cd "$out/src" && SARHAD_DB=durable DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only DJANGO_SETTINGS_MODULE=config.settings \
  python -Bc "from django.contrib.staticfiles.storage import staticfiles_storage as s; print(s.url('app.css'))")
