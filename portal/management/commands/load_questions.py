from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from academics.models import Course
from portal.models import Question
from portal.questions import read_bank

BANK = Path(__file__).resolve().parents[2] / 'bank'


class Command(BaseCommand):
    help = 'Tayyor savollarni qoralama qilib yuklaydi. Bor savollarga tegmaydi.'

    def add_arguments(self, parser):
        parser.add_argument('bank', choices=sorted(path.stem for path in BANK.glob('*.txt')))
        parser.add_argument('--course', required=True, help='Kursning aniq nomi, masalan "Ingliz tili"')

    def handle(self, *args, bank, course, **options):
        try:
            target = Course.objects.get(name__iexact=course, is_active=True)
            rows = read_bank((BANK / f'{bank}.txt').read_text(encoding='utf-8').splitlines())
        except Course.DoesNotExist:
            raise CommandError('Bu nomdagi faol kurs topilmadi.') from None
        except ValidationError as exc:
            raise CommandError(' '.join(exc.messages)) from None
        with transaction.atomic():
            known = set(Question.objects.filter(course=target).values_list('text', flat=True))
            new = [Question(course=target, **row) for row in rows if row['text'] not in known]
            Question.objects.bulk_create(new)
        self.stdout.write(f'added={len(new)} already_there={len(rows) - len(new)}')
