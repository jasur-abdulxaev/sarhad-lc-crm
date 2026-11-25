"""Apply Django migrations as the deployment-only DB owner."""

import os
import sys
from pathlib import Path

import django
from django.conf import settings
from django.core.management import call_command
from django.db import connection, transaction


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()
    if settings.DATABASES['default']['USER'] != 'sarhad_migrator':
        raise RuntimeError('Deployment migration requires the Sarhad migrator role.')
    call_command('migrate', interactive=False)
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute('REVOKE INSERT, UPDATE, DELETE ON public.django_migrations FROM sarhad_runtime')
        cursor.execute('REVOKE UPDATE, DELETE ON public.academics_auditevent, public.accounts_securityevent FROM sarhad_runtime')


if __name__ == '__main__':
    main()
