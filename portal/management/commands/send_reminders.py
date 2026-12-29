import time

from django.conf import settings
from django.core.management.base import BaseCommand

from django.utils import timezone

from portal import reminders, telegram


class Command(BaseCommand):
    help = 'Shu soat vaqti bo‘lganlarga Telegram eslatmasi, har kimga kuniga ikki marta. Har kuni 9 dan 21 gacha har soat boshida bir marta ishga tushiriladi.'

    def add_arguments(self, parser):
        parser.add_argument('--hour', type=int, help='Hozirgi soat o‘rniga')

    def handle(self, *args, hour, **options):
        messages = reminders.due(timezone.localtime().hour if hour is None else hour) if settings.TELEGRAM_BOT_TOKEN else []
        button = telegram.app_button('🎯 Mashqni boshlash')
        for chat, text in messages:
            telegram.send_and_wait(chat, text, parse_mode='HTML', **button)
            if not settings.CLOUDFLARE:
                time.sleep(0.05)  # Telegram accepts about 30 messages a second
        self.stdout.write(f'reminders={len(messages)}')
