#!/bin/sh
set -eu
if [ "${ENV:-}" != test ]; then
  echo 'Synthetic import rehearsal requires ENV=test.' >&2
  exit 2
fi
exec python manage.py test academics.test_student_import --noinput --keepdb
