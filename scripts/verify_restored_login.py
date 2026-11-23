"""Synthetic demo login smoke; refuse to mutate the original DB."""
import json
from pathlib import Path

import pyotp

from django.conf import settings
from django.test import Client, override_settings

from accounts.models import User

if '_restore_' not in settings.DATABASES['default']['NAME']:
    raise RuntimeError('Restored database required.')
credentials = json.loads(Path('.local/demo-credentials.json').read_text())
owner = User.objects.get(username='demo-owner', role=User.Role.SUPERADMIN)
seed = pyotp.random_base32()
with override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=['testserver'],
        OWNER_MFA_REQUIRED=True, OWNER_MFA_KEYS={str(owner.pk): seed}):
    client = Client()
    response = client.post('/login/', {'username': 'demo-owner', 'password': credentials['demo-owner'],
        'mfa_code': pyotp.TOTP(seed).now()})
    if response.status_code != 302 or client.get('/').status_code != 200:
        raise RuntimeError('Restored owner login failed.')
print('Restored synthetic owner login PASS.')
