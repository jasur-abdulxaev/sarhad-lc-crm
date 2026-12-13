from django.core.management.base import BaseCommand

from accounts.services import prune_login_throttles


class Command(BaseCommand):
    help = 'Eskirgan va blokda bo‘lmagan login cheklovi hisoblagichlarini o‘chiradi.'

    def handle(self, *args, **options):
        deleted = prune_login_throttles()
        self.stdout.write(f'O‘chirilgan hisoblagichlar: {deleted}')
