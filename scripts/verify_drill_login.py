"""Synthetic sign-in and readiness verification for a freshly restored database."""

import os
import re

from django.conf import settings
from django.test import Client


if not re.fullmatch(r'sarhad_restore_[0-9a-f]{12}', settings.DATABASES['default']['NAME']):
    raise RuntimeError('Restore-only database required')
client = Client()
if client.get('/readyz/').status_code != 200:
    raise RuntimeError('Restored database is not ready')
response = client.post('/login/', {
    'username': os.environ['SARHAD_DRILL_USERNAME'],
    'password': os.environ['SARHAD_DRILL_PASSWORD'],
})
if response.status_code != 302 or client.get('/').status_code != 200:
    raise RuntimeError('Synthetic login failed on restored database')
