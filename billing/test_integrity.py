import io
import os
import subprocess
import sys

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from academics.models import Student
from billing.management.commands.verify_integrity import inspect
from gamification.models import CoinWallet


class IntegrityChecksTests(TestCase):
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
