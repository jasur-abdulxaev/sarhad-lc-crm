import csv
import json
import re
from pathlib import Path

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.db.models.functions import Upper

from accounts.models import User
from academics.models import Student
from academics.services import _actor, save_record
from billing.models import Invoice, Payment
from billing.services import MAX_MONEY, available, invoice_state


STUDENT_FIELDS = ('internal_code', 'full_name', 'phone', 'parent_contact_name', 'parent_contact', 'notes', 'status')
BALANCE_FIELDS = ('debt_uzs', 'credit_uzs')
HEADERS = (*STUDENT_FIELDS, *BALANCE_FIELDS)


def read_rows(source):
    reader = csv.DictReader(source, strict=True)
    headers = reader.fieldnames or []
    if len(headers) != len(HEADERS) or set(headers) != set(HEADERS):
        raise ValidationError('CSV ustunlari hujjatdagi shablonga mos bo‘lsin.')
    rows = {}
    errors = []
    for row in reader:
        line = reader.line_num
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValidationError('Ustunlar soni sarlavhaga mos kelmadi.')
            fields = {key: row[key].strip() for key in STUDENT_FIELDS}
            fields['internal_code'] = fields['internal_code'].upper()
            code = fields['internal_code']
            if code in rows:
                raise ValidationError('Faylda ichki kod takrorlangan.')
            try:
                Student(**fields).full_clean(validate_unique=False)
            except ValidationError:
                raise ValidationError('O‘quvchi maydonlarida noto‘g‘ri yoki yetishmayotgan qiymat bor.') from None
            amounts = [row[key].strip() for key in BALANCE_FIELDS]
            if any(not re.fullmatch(r'[0-9]{1,13}', value) or int(value) > MAX_MONEY for value in amounts):
                raise ValidationError('Balanslar nol yoki musbat butun UZS bo‘lsin.')
            rows[code] = (line, fields, tuple(map(int, amounts)))
        except ValidationError as exc:
            errors.extend(f'{line}-qator: {message}' for message in exc.messages)
    if errors or not rows:
        raise ValidationError(errors or ['CSVda import qilinadigan qator yo‘q.'])
    return rows


@transaction.atomic
def reconcile_students(rows, *, actor, apply):
    actor = _actor(actor)
    existing = Student.objects.annotate(code=Upper('internal_code')).filter(code__in=rows).order_by('pk')
    if apply:
        existing = existing.select_for_update()
    matches = {}
    for student in existing:
        if student.code in matches:
            raise ValidationError(f'{rows[student.code][0]}-qator: bazada ichki kod bir nechta yozuvga mos.')
        matches[student.code] = student
    pending = []
    totals = [0, 0]
    for code, (line, fields, amounts) in rows.items():
        student = matches.get(code)
        if student is None:
            if any(amounts):
                raise ValidationError(f'{line}-qator: yangi o‘quvchi uchun boshlang‘ich pul qoldig‘i tekshiruvdan o‘tmadi.')
            pending.append(fields)
        else:
            if any(getattr(student, key) != value for key, value in fields.items()):
                raise ValidationError(f'{line}-qator: mavjud o‘quvchi maydonlari CSV bilan farq qiladi.')
            debt = sum(invoice_state(invoice)['debt'] for invoice in Invoice.objects.filter(enrollment__student=student))
            credit = sum(available(payment) for payment in Payment.objects.filter(student=student))
            if amounts != (debt, credit):
                raise ValidationError(f'{line}-qator: qarz yoki avans amaldagi ledger bilan mos emas.')
        totals = [left + right for left, right in zip(totals, amounts)]
    if apply:
        for fields in pending:
            save_record(actor=actor, model=Student, data=fields)
    return {'mode': 'apply' if apply else 'preview', 'new': len(pending), 'existing': len(matches),
        'debt_uzs': totals[0], 'credit_uzs': totals[1]}


class Command(BaseCommand):
    help = 'O‘quvchilar CSVini tekshiring va ixtiyoriy qo‘shing.'

    def add_arguments(self, parser):
        parser.add_argument('file', type=Path)
        parser.add_argument('--actor', required=True)
        parser.add_argument('--apply', action='store_true')

    def handle(self, *args, **options):
        actor = User.objects.filter(username=options['actor'], is_active=True,
            role__in=[User.Role.ADMIN, User.Role.SUPERADMIN]).first()
        if actor is None:
            raise CommandError('Faol boshqaruv xodimi topilmadi.')
        try:
            with options['file'].open(encoding='utf-8-sig', newline='') as source:
                rows = read_rows(source)
            result = reconcile_students(rows, actor=actor, apply=options['apply'])
        except ValidationError as exc:
            raise CommandError('\n'.join(exc.messages[:25])) from None
        except PermissionDenied:
            raise CommandError('Faol boshqaruv xodimi topilmadi.') from None
        except (OSError, UnicodeError, csv.Error):
            raise CommandError('CSV ochilmadi yoki UTF-8 CSV formati noto‘g‘ri.') from None
        except IntegrityError:
            raise CommandError('Bazadagi yozuvlar o‘zgardi. Faylni qayta tekshiring.') from None
        self.stdout.write(json.dumps(result, ensure_ascii=False))
