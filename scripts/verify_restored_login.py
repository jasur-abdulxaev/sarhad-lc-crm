"""Synthetic demo login smoke; refuse to mutate the original DB."""
import json
from pathlib import Path

from django.conf import settings
from django.test import Client, override_settings

if '_restore_' not in settings.DATABASES['default']['NAME']:
    raise RuntimeError('Restored database required.')
credentials = json.loads(Path('.local/demo-credentials.json').read_text())
with override_settings(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=['testserver']):
    client = Client()
    response = client.post('/login/', {'username': 'demo-owner', 'password': credentials['demo-owner']})
    if response.status_code != 302 or client.get('/').status_code != 200:
        raise RuntimeError('Restored owner login failed.')
print('Restored synthetic owner login PASS.')
