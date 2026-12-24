from django.core.management.base import BaseCommand

from portal.services import forget_guests


class Command(BaseCommand):
    help = '12 oy davomida ilovaga kirmagan mehmonlarni o‘chiradi. Har kuni bir marta ishga tushiriladi.'

    def handle(self, *args, **options):
        self.stdout.write(f'forgotten_guests={forget_guests()}')
