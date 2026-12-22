import json

from django.core.management.base import BaseCommand, CommandError

from cloudflare.transfer import load


class Command(BaseCommand):
    help = 'export_data faylini bo‘sh SQLite bazaga ko‘chiradi.'

    def add_arguments(self, parser):
        parser.add_argument('path')

    def handle(self, *args, **options):
        with open(options['path'], encoding='utf-8') as source:
            try:
                counts = load(json.load(source))
            except ValueError as exc:
                raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(counts, sort_keys=True))
