import time

from django.conf import settings
from django.core.management.base import BaseCommand

from django.utils import timezone

from portal import reminders, telegram


class Command(BaseCommand):
    help = 'Shu soat vaqti bo‘lgan va bugun o‘ynamaganlarga Telegram eslatmasi. Har kuni 9 dan 21 gacha har soat boshida bir marta ishga tushiriladi.'

    def add_arguments(self, parser):
        parser.add_argument('--hour', type=int, help='Hozirgi soat o‘rniga')

    def handle(self, *args, hour, **options):
        messages = reminders.due(timezone.localtime().hour if hour is None else hour) if settings.TELEGRAM_BOT_TOKEN else []
        for chat, text in messages:
            telegram.send_and_wait(chat, text)
            if not settings.CLOUDFLARE:
                time.sleep(0.05)  # Telegram accepts about 30 messages a second
        self.stdout.write(f'reminders={len(messages)}')
