from django.core.management.base import BaseCommand

from cloudflare.backup import export_rows


class Command(BaseCommand):
    help = 'Barcha yozuvlarni bir lahzalik holatda, vaqtlarini qisqartirmay faylga chiqaradi. Faqat o‘qiydi.'

    def add_arguments(self, parser):
        parser.add_argument('path')

    def handle(self, *args, **options):
        count = 0
        with open(options['path'], 'w', encoding='utf-8') as target:
            for row in export_rows():
                target.write(('[' if not count else ',\n') + row)
                count += 1
            target.write(']' if count else '[]')
        self.stdout.write(f'exported_rows={count}')
