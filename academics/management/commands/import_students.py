import csv
import hashlib
import json
import re
from pathlib import Path
from uuid import UUID

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, connection, transaction
from django.db.models.functions import Upper

from accounts.models import User
from academics.models import AuditEvent, Student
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


def lock_batch(batch):
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))', ['sarhad-import:' + str(batch)])


@transaction.atomic
def reconcile_students(rows, *, actor, apply, batch=None, comparison=None):
    if comparison is not None and not apply and not connection.savepoint_ids:
        with connection.cursor() as cursor:
            cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
    actor = _actor(actor)
    batch_id = UUID(str(batch)) if batch and apply else None
    if batch_id:
        lock_batch(batch_id)
        marker = AuditEvent.objects.filter(action='student.import.batch', entity_id=batch_id).first()
        digest = hashlib.sha256(json.dumps(sorted(rows.items()), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        reversed_batch = AuditEvent.objects.filter(action='student.import.reversed', entity_id=batch_id).exists()
        if reversed_batch or (marker and marker.changes.get('sha256') != digest):
            raise ValidationError('Import batch avval ishlatilgan yoki qaytarilgan.')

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
        error = ''
        debt = credit = 0
        if student is None:
            if any(amounts):
                error = 'Yangi o‘quvchi uchun boshlang‘ich pul qoldig‘i tasdiqlanmagan.'
            else:
                pending.append(fields)
        else:
            if any(getattr(student, key) != value for key, value in fields.items()):
                error = 'Mavjud o‘quvchi maydonlari CSV bilan farq qiladi.'
            debt = sum(invoice_state(invoice)['debt'] for invoice in Invoice.objects.filter(enrollment__student=student))
            credit = sum(available(payment) for payment in Payment.objects.filter(student=student))
            if not error and amounts != (debt, credit):
                error = 'Qarz yoki avans amaldagi ledger bilan mos emas.'
        if comparison is not None:
            comparison.append({'row': line, 'match': 'existing' if student else 'new',
                'source_debt_uzs': amounts[0], 'ledger_debt_uzs': debt, 'source_credit_uzs': amounts[1],
                'ledger_credit_uzs': credit, 'reject_reason': error})
        if error and (apply or comparison is None):
            raise ValidationError(f'{line}-qator: {error}')
        totals = [left + right for left, right in zip(totals, amounts)]
    if apply:
        for fields in pending:
            student = save_record(actor=actor, model=Student, data=fields)
            if batch_id:
                AuditEvent.objects.create(actor=actor, action='student.import.created', entity='student',
                    entity_id=student.pk, changes={'batch_id': str(batch_id), 'created_version': student.version})
        if batch_id and not marker:
            AuditEvent.objects.create(actor=actor, action='student.import.batch', entity='student-import',
                entity_id=batch_id, changes={'sha256': digest, 'rows': len(rows), 'new': len(pending)})
    result = {'mode': 'apply' if apply else 'preview', 'new': len(pending), 'existing': len(matches),
              'debt_uzs': totals[0], 'credit_uzs': totals[1]}
    if batch_id:
        result['batch_id'] = str(batch_id)
    return result


class Command(BaseCommand):
    help = 'O‘quvchilar CSVini tekshiring va ixtiyoriy qo‘shing.'

    def add_arguments(self, parser):
        parser.add_argument('file', type=Path)
        parser.add_argument('--actor', required=True)
        parser.add_argument('--apply', action='store_true')
        parser.add_argument('--batch', type=UUID, help='Operator assigned UUID for an attributable apply.')
        parser.add_argument('--report', type=Path, help='Write row-level CSV comparison on preview only.')

    def handle(self, *args, **options):
        actor = User.objects.filter(username=options['actor'], is_active=True,
            role__in=[User.Role.ADMIN, User.Role.SUPERADMIN]).first()
        if actor is None:
            raise CommandError('Faol boshqaruv xodimi topilmadi.')
        report = options['report']
        if report and options['apply']:
            raise CommandError('--report faqat dry-run uchun.')
        if options['batch'] and not options['apply']:
            raise CommandError('--batch faqat --apply bilan ishlatiladi.')
        comparison = [] if report else None
        try:
            with options['file'].open(encoding='utf-8-sig', newline='') as source:
                rows = read_rows(source)
            result = reconcile_students(rows, actor=actor, apply=options['apply'],
                                        batch=options['batch'], comparison=comparison)
            if report:
                with report.open('x', encoding='utf-8', newline='') as output:
                    writer = csv.DictWriter(output, fieldnames=tuple(comparison[0]))
                    writer.writeheader()
                    writer.writerows(comparison)
                    existing = sum(row['match'] == 'existing' for row in comparison)
                    rejected = sum(bool(row['reject_reason']) for row in comparison)
                    fields = ('source_debt_uzs', 'ledger_debt_uzs', 'source_credit_uzs', 'ledger_credit_uzs')
                    totals = {field: sum(row[field] for row in comparison) for field in fields}
                    writer.writerow({'row': 'TOTAL',
                        'match': f'source={len(comparison)}, matched={existing}, new={len(comparison) - existing}',
                        'reject_reason': f'rejected={rejected}', **totals})
                if rejected:
                    raise CommandError(f'Dry-run rad etildi. {rejected} qator hisobotda ko‘rsatilgan.')
                self.stdout.write(json.dumps({'mode': 'preview', 'rows': len(comparison), 'rejected': 0}))
                return
        except ValidationError as exc:
            raise CommandError('\n'.join(exc.messages[:25])) from None
        except PermissionDenied:
            raise CommandError('Faol boshqaruv xodimi topilmadi.') from None
        except (OSError, UnicodeError, csv.Error):
            raise CommandError('CSV ochilmadi yoki UTF-8 CSV formati noto‘g‘ri.') from None
        except IntegrityError:
            raise CommandError('Bazadagi yozuvlar o‘zgardi. Faylni qayta tekshiring.') from None
        self.stdout.write(json.dumps(result, ensure_ascii=False))
