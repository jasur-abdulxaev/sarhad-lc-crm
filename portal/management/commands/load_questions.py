from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from academics.models import Course
from portal.starter import BANK, add_questions


class Command(BaseCommand):
    help = 'Tayyor savollarni qoralama qilib yuklaydi. Bor savollarga tegmaydi.'

    def add_arguments(self, parser):
        parser.add_argument('bank', choices=sorted(path.stem for path in BANK.glob('*.txt')))
        parser.add_argument('--course', required=True, help='Kursning aniq nomi, masalan "Ingliz tili"')

    def handle(self, *args, bank, course, **options):
        try:
            target = Course.objects.get(name__iexact=course, is_active=True)
            added, there = add_questions(target, bank)
        except Course.DoesNotExist:
            raise CommandError('Bu nomdagi faol kurs topilmadi.') from None
        except ValidationError as exc:
            raise CommandError(' '.join(exc.messages)) from None
        self.stdout.write(f'added={added} already_there={there}')
