"""Local-only synthetic accounts; random passwords are written to ignored .local.

Run: scripts/dev.ps1 shell -c "exec(open('scripts/seed_demo.py', encoding='utf-8').read())"
Never run against a real database. The command refuses non-debug environments.
"""
import json
import secrets
from pathlib import Path

from django.conf import settings
from django.db import transaction
from accounts.models import User

if not settings.DEBUG:
    raise RuntimeError('Demo faqat DEBUG lokal muhit uchun.')

destination = Path('.local/demo-credentials.json')
if destination.exists():
    raise RuntimeError('Demo credential mavjud; avtomatik parol almashtirilmaydi.')

credentials = {}
with transaction.atomic():
    for name, role in [('demo-owner', 'SUPERADMIN'), ('demo-admin', 'ADMIN'), ('demo-teacher', 'TEACHER')]:
        if User.objects.filter(username=name).exists():
            raise RuntimeError('Demo login band; mavjud hisob almashtirilmaydi.')
        password = secrets.token_urlsafe(24)
        User.objects.create_user(username=name, first_name='Sinov', password=password, role=role,
                                 must_change_password=False)
        credentials[name] = password
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(credentials), encoding='utf-8')
print('Uchta sun’iy hisob yaratildi; parollar .local/demo-credentials.json ichida (Gitdan tashqari).')
