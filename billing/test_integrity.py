import io
import os
import subprocess
import sys
import uuid

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection, transaction
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from academics.models import Student
from academics.tests import DataMixin
from billing.management.commands.verify_integrity import inspect
from gamification import services as coins
from gamification.models import CoinEntry, CoinWallet


class CoinReversalIntegrityTests(DataMixin, TestCase):
    def test_valid_deduction_reversal(self):
        context = dict(actor=self.teacher, group_id=self.group.pk, student_id=self.student.pk)
        coins.award(**context, amount=10, key=uuid.uuid4())
        entry = coins.deduct(**context, amount=4, reason='Test', key=uuid.uuid4())
        coins.reverse_award(actor=self.admin, entry_id=entry.pk, reason='Test', key=uuid.uuid4())
        self.assertEqual(inspect()['integrity'], 'pass')

    def test_wrong_reversal_amount_wallet_and_kind_are_rejected(self):
        cases = [
            (CoinEntry.Kind.DEDUCTION, -4, False),
            (CoinEntry.Kind.DEDUCTION, 4, True),
            (CoinEntry.Kind.ADJUSTMENT, 4, False),
        ]
        for kind, amount, different_wallet in cases:
            with self.subTest(kind=kind, amount=amount, different_wallet=different_wallet), transaction.atomic():
                original_wallet = CoinWallet.objects.create(student=self.student, balance=-4)
                original = CoinEntry.objects.create(wallet=original_wallet, kind=kind, amount=-4,
                    group=self.group, actor=self.admin)
                wallet = CoinWallet.objects.create(student=self.foreign, balance=0) if different_wallet else original_wallet
                wallet.balance += amount
                wallet.save(update_fields=['balance'])
                reversal = CoinEntry.objects.create(wallet=wallet, kind=CoinEntry.Kind.REVERSAL,
                    amount=amount, reversal_of=original, actor=self.admin)
                with self.assertRaisesRegex(CommandError, f'coin-reversal:{reversal.pk}'):
                    inspect()
                transaction.set_rollback(True)


class IntegrityChecksTests(TestCase):
    def test_wallet_count_does_not_increase_reconciliation_queries(self):
        with CaptureQueriesContext(connection) as before:
            self.assertEqual(inspect()['integrity'], 'pass')
        students = Student.objects.bulk_create([
            Student(internal_code=f'COUNTCHECK{index}', full_name='Synthetic check') for index in range(20)])
        CoinWallet.objects.bulk_create([CoinWallet(student=student) for student in students])
        with CaptureQueriesContext(connection) as after:
            self.assertEqual(inspect()['integrity'], 'pass')
        self.assertEqual(len(after), len(before))

    def test_corrupt_wallet_cache_is_detected_without_repairing_history(self):
        student = Student.objects.create(internal_code='CHECK001', full_name='Synthetic check')
        wallet = CoinWallet.objects.create(student=student, balance=10)
        with self.assertRaises(CommandError):
            inspect()
        wallet.refresh_from_db()
        self.assertEqual(wallet.balance, 10)
        wallet.balance = 0
        wallet.save()
        result = inspect()
        self.assertEqual(result['integrity'], 'pass')
        self.assertEqual(result['tables']['gamification.coinwallet']['rows'], 1)
        self.assertEqual(len(result['tables']['gamification.coinwallet']['sha256']), 64)

    def test_snapshot_identifier_injection_is_rejected_before_sql(self):
        with self.assertRaises(CommandError):
            call_command('verify_integrity', snapshot="bad'; DROP TABLE accounts_user;--", stdout=io.StringIO())

    def test_isolated_runtime_refuses_source_database(self):
        env = {**os.environ, 'DJANGO_SECRET_KEY': 'test-only-isolated-settings-4875136',
            'SARHAD_ISOLATED_DB_KIND': 'training', 'PGDATABASE': 'sarhad'}
        result = subprocess.run([sys.executable, '-c', 'import config.settings'], env=env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Isolated validation database required', result.stderr)
