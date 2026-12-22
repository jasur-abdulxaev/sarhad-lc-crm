from urllib.parse import urlsplit

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from portal import telegram


class Command(BaseCommand):
    help = 'Telegram botni saytga ulaydi: webhook va «Do‘kon» menyu tugmasi.'

    def add_arguments(self, parser):
        parser.add_argument('--url', required=True, help='Saytning HTTPS manzili, masalan https://example.com')

    def handle(self, *args, url, **options):
        parts = urlsplit(url)
        if not settings.TELEGRAM_BOT_TOKEN:
            raise CommandError('TELEGRAM_BOT_TOKEN kerak.')
        if parts.scheme != 'https' or not parts.netloc:
            raise CommandError('HTTPS manzil kerak.')
        origin = f'https://{parts.netloc}'
        try:
            telegram.call('setWebhook', {'url': origin + '/telegram/webhook/', 'secret_token': telegram.webhook_secret(),
                'allowed_updates': ['message']})
            telegram.call('setChatMenuButton', {'menu_button': {'type': 'web_app', 'text': 'Do‘kon',
                'web_app': {'url': origin + '/app/'}}})
        except Exception:
            raise CommandError('Telegram so‘rovni qabul qilmadi. Token va manzilni tekshiring.') from None
        self.stdout.write('Telegram bot ulandi.')
