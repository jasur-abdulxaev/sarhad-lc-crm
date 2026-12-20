"""Probe the DB and migration health from inside the application container."""

import os
import urllib.request


with urllib.request.urlopen(urllib.request.Request(
        'http://127.0.0.1:8000/readyz/',
        headers={'Host': os.environ['DJANGO_ALLOWED_HOSTS'].split(',')[0]}), timeout=4) as response:
    if response.status != 200:
        raise SystemExit(1)
