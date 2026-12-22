import time

from django.conf import settings
from django.core.management.base import BaseCommand

from portal import practice, telegram


class Command(BaseCommand):
    help = 'Bugungi savollarni yechmagan o‘quvchilarga Telegram eslatmasi. Har kuni kechqurun bir marta ishga tushiriladi.'

    def handle(self, *args, **options):
        messages = practice.reminders() if settings.TELEGRAM_BOT_TOKEN else []
        for chat, text in messages:
            telegram.send_and_wait(chat, text)
            if not settings.CLOUDFLARE:
                time.sleep(0.05)  # Telegram accepts about 30 messages a second
        self.stdout.write(f'reminders={len(messages)}')
