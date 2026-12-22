from django.core.management.base import BaseCommand

from portal.services import expire_frozen_coins


class Command(BaseCommand):
    help = 'Ketganiga 1 oy bo‘lgan o‘quvchilarning muzlatilgan coinlarini yopadi. Har kuni bir marta ishga tushiriladi.'

    def handle(self, *args, **options):
        self.stdout.write(f'expired_wallets={expire_frozen_coins()}')
