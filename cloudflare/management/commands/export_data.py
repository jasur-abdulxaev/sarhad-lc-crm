import json
from datetime import date, datetime, time

from django.apps import apps
from django.core import serializers
from django.core.management.base import BaseCommand
from django.db import transaction

from cloudflare.compat import repeatable_read

APPS = ('accounts', 'academics', 'billing', 'gamification', 'portal', 'reporting')


def exact(value):
    # Django's own JSON export cuts microseconds, which would change history timestamps.
    return value.isoformat() if isinstance(value, (datetime, date, time)) else str(value)


class Command(BaseCommand):
    help = 'Barcha yozuvlarni bir lahzalik holatda, vaqtlarini qisqartirmay faylga chiqaradi. Faqat o‘qiydi.'

    def add_arguments(self, parser):
        parser.add_argument('path')

    def handle(self, *args, **options):
        models = [model for app in APPS for model in apps.get_app_config(app).get_models()]
        with transaction.atomic(), open(options['path'], 'w', encoding='utf-8') as target:
            repeatable_read(read_only=True)
            rows = [row for model in models for row in
                    serializers.serialize('python', model._base_manager.order_by('pk'))]
            json.dump(rows, target, ensure_ascii=False, default=exact)
        self.stdout.write(f'exported_rows={len(rows)}')
