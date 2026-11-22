from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import SecurityEvent, User


class Command(BaseCommand):
    help = 'Ikkinchi faktor almashtirilgach, shu superadmin sessiyalarini bekor qiling.'

    def add_arguments(self, parser):
        parser.add_argument('username')

    @transaction.atomic
    def handle(self, *args, **options):
        owner = User.objects.select_for_update().filter(
            username=options['username'], role=User.Role.SUPERADMIN).first()
        if owner is None:
            raise CommandError('Superadmin topilmadi.')
        owner.session_version += 1
        owner.save(update_fields=['session_version'])
        SecurityEvent.objects.create(target=owner, action='owner.sessions_revoked')
        self.stdout.write(self.style.SUCCESS('Superadmin sessiyalari bekor qilindi.'))
