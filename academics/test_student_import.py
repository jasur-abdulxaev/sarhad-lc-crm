import csv
import io
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from academics.management.commands import import_students as importer
from academics.models import Enrollment, Student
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
