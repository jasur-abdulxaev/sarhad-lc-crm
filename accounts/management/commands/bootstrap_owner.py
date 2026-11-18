import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from accounts.models import User


class Command(BaseCommand):
    help = 'Birinchi superadminni interaktiv yarating. Parol argv yoki logga yozilmaydi.'

    def handle(self, *args, **options):
        username = input('Superadmin login: ').strip()
        password = getpass.getpass('Parol: ')
        if password != getpass.getpass('Parolni takrorlang: '):
            raise CommandError('Parollar mos emas.')
        try:
            with transaction.atomic():
                # Serialize even the first-ever bootstrap, before any User row exists.
                from django.db import connection
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_xact_lock(73140211)')
                if User.objects.filter(role=User.Role.SUPERADMIN).exists():
                    raise CommandError('Superadmin allaqachon bor.')
                user = User(username=username, role=User.Role.SUPERADMIN, must_change_password=False)
                user.full_clean(exclude=['password'])
                validate_password(password, user)
                user.set_password(password)
                user.save()
        except ValidationError as exc:
            raise CommandError('; '.join(exc.messages)) from exc
        self.stdout.write(self.style.SUCCESS('Superadmin yaratildi.'))
