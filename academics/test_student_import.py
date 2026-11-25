import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils import timezone

from academics.management.commands import import_students as importer
from academics.management.commands.rollback_student_import import reverse_batch
from academics.models import AuditEvent, Enrollment, Student
from academics.tests import DataMixin
from billing.models import Invoice, Payment


def source(*rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=importer.HEADERS)
    writer.writeheader()
    writer.writerows(rows)
    buffer.seek(0)
    return buffer


class StudentImportTests(DataMixin, TestCase):
    def new_student(self, code):
        return dict(internal_code=code, full_name='Synthetic import', phone='', parent_contact_name='Synthetic guardian',
            parent_contact='+999000000090', notes='', status='active', debt_uzs=0, credit_uzs=0)

    def test_command_dry_run_then_apply_and_retry(self):
        def run(apply):
            stdout = io.StringIO()
            with patch('pathlib.Path.open', return_value=source(self.new_student('import-1'))):
                call_command('import_students', 'synthetic.csv', '--actor', self.admin.username,
                    apply=apply, stdout=stdout)
            return stdout.getvalue()

        self.assertIn('"mode": "preview"', run(False))
        self.assertFalse(Student.objects.filter(internal_code='IMPORT-1').exists())
        self.assertIn('"new": 1', run(True))
        self.assertIn('"existing": 1', run(True))
        self.assertEqual(Student.objects.filter(internal_code='IMPORT-1').count(), 1)

    def test_reconciliation_keeps_financial_history_unchanged(self):
        enrollment = Enrollment.objects.get(student=self.student, group=self.group)
        Invoice.objects.create(enrollment=enrollment, billing_month=self.today.replace(day=1), gross=30000,
            discount=0, net=30000, calculation={}, actor=self.admin)
        Payment.objects.create(student=self.student, amount=15000, method='cash', received_at=timezone.now(), actor=self.admin)
        fields = {field: getattr(self.student, field) for field in importer.STUDENT_FIELDS}
        row = dict(fields, debt_uzs=30000, credit_uzs=15000)
        results = importer.reconcile_students(importer.read_rows(source(row)), actor=self.admin, apply=True)
        self.assertEqual((results['debt_uzs'], results['credit_uzs']), (30000, 15000))
        with self.assertRaises(ValidationError):
            importer.reconcile_students(importer.read_rows(source(dict(row, credit_uzs=1))),
                actor=self.admin, apply=True)
        self.assertEqual((Invoice.objects.count(), Payment.objects.count()), (1, 1))

    def test_duplicate_and_failed_write_leave_no_partial_import(self):
        row = self.new_student('IMPORT-1')
        with self.assertRaisesMessage(ValidationError, 'Faylda ichki kod takrorlangan'):
            importer.read_rows(source(row, dict(row, internal_code='import-1')))
        rows = importer.read_rows(source(row, self.new_student('IMPORT-2')))
        actual_save = importer.save_record

        def save(**kwargs):
            if kwargs['data']['internal_code'] == 'IMPORT-2':
                raise ValidationError('Synthetic write failure')
            return actual_save(**kwargs)

        with patch.object(importer, 'save_record', side_effect=save), self.assertRaises(ValidationError):
            importer.reconcile_students(rows, actor=self.admin, apply=True)
        self.assertFalse(Student.objects.filter(internal_code__startswith='IMPORT-').exists())

    def test_batch_preview_apply_retry_and_reversal_are_attributable(self):
        row = self.new_student('BATCH-1')
        rows = importer.read_rows(source(row))
        batch = uuid4()
        result = importer.reconcile_students(rows, actor=self.admin, apply=True, batch=batch)
        self.assertEqual(result['new'], 1)
        self.assertEqual(importer.reconcile_students(rows, actor=self.admin, apply=True, batch=batch)['existing'], 1)
        changed = importer.read_rows(source(dict(row, full_name='Changed synthetic name')))
        with self.assertRaises(ValidationError):
            importer.reconcile_students(changed, actor=self.admin, apply=True, batch=batch)
        self.assertEqual(reverse_batch(actor=self.admin, batch=batch, reason='Synthetic reversal', apply=False)['archived'], 1)
        self.assertEqual(Student.objects.get(internal_code='BATCH-1').status, 'active')
        reverse_batch(actor=self.admin, batch=batch, reason='Synthetic reversal', apply=True)
        self.assertEqual(Student.objects.get(internal_code='BATCH-1').status, 'archived')
        self.assertTrue(reverse_batch(actor=self.admin, batch=batch, reason='Synthetic reversal', apply=True)['already_reversed'])
        self.assertEqual(AuditEvent.objects.filter(action='student.import.reversed', entity_id=batch).count(), 1)
        with self.assertRaises(ValidationError):
            importer.reconcile_students(rows, actor=self.admin, apply=True, batch=batch)

    def test_batch_reversal_refuses_student_with_financial_history(self):
        batch = uuid4()
        rows = importer.read_rows(source(self.new_student('BATCH-2')))
        importer.reconcile_students(rows, actor=self.admin, apply=True, batch=batch)
        student = Student.objects.get(internal_code='BATCH-2')
        Payment.objects.create(student=student, amount=5000, method='cash', received_at=timezone.now(), actor=self.admin)
        with self.assertRaises(CommandError):
            reverse_batch(actor=self.admin, batch=batch, reason='Synthetic reversal', apply=True)
        self.assertEqual(Student.objects.get(pk=student.pk).status, 'active')
        self.assertEqual(Payment.objects.filter(student=student).count(), 1)

    def test_report_contains_row_counts_and_rejects_nonzero_new_balance(self):
        with TemporaryDirectory() as directory:
            input_path = Path(directory) / 'source.csv'
            report_path = Path(directory) / 'dry-run.csv'
            input_path.write_text(source(self.new_student('VALID'), self.new_student('REJECT') |
                                         {'debt_uzs': 1}).read(), encoding='utf-8')
            with self.assertRaises(CommandError):
                call_command('import_students', str(input_path), '--actor', self.admin.username,
                             '--report', str(report_path))
            with report_path.open(encoding='utf-8', newline='') as report:
                rows = list(csv.DictReader(report))
            self.assertEqual([(row['match'], row['source_debt_uzs'], row['ledger_debt_uzs']) for row in rows[:-1]],
                             [('new', '0', '0'), ('new', '1', '0')])
            self.assertTrue(rows[-2]['reject_reason'])
            self.assertEqual((rows[-1]['row'], rows[-1]['source_debt_uzs']), ('TOTAL', '1'))
            self.assertFalse(Student.objects.filter(internal_code__in=['VALID', 'REJECT']).exists())
            report_path.unlink()
            input_path.write_text(source(self.new_student('VALID')).read(), encoding='utf-8')
            result = io.StringIO()
            call_command('import_students', str(input_path), '--actor', self.admin.username,
                         '--report', str(report_path), stdout=result)
            self.assertEqual(json.loads(result.getvalue())['rejected'], 0)
