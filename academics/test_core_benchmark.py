import json
import os
import subprocess
import sys
import textwrap
from types import SimpleNamespace
from unittest import skipUnless
from unittest.mock import patch

from django.db import connection
from django.test import TestCase

from gamification.models import CoinCategory, Reward
from scripts import benchmark_core
from .models import Room


@skipUnless(connection.vendor == 'postgresql', 'The benchmark script is only for PostgreSQL.')
class CoreBenchmarkSafetyTests(TestCase):
    def benchmark_environment(self):
        return patch.object(benchmark_core, 'settings', SimpleNamespace(
            DATABASES={'default': {'NAME': 'sarhad_bench_202611260001'}}))

    def check_existing_record_refused(self, model, **fields):
        record = model.objects.create(**fields)
        with self.benchmark_environment(), patch.dict(os.environ, SARHAD_ISOLATED_DB_KIND='bench'), \
                patch.object(benchmark_core, 'seed') as seed:
            with self.assertRaisesMessage(RuntimeError, 'database must be empty'):
                benchmark_core.main()
        seed.assert_not_called()
        self.assertTrue(model.objects.filter(pk=record.pk).exists())
        self.assertEqual(model.objects.count(), 1)

    def test_room_only_database_is_refused_without_seeding(self):
        self.check_existing_record_refused(Room, name='Synthetic existing room', capacity=24)

    def test_reward_only_database_is_refused_without_seeding(self):
        self.check_existing_record_refused(Reward, name='Synthetic existing reward', coin_price=80, stock=1)

    def test_category_only_database_is_refused_without_seeding(self):
        self.check_existing_record_refused(CoinCategory, name='Synthetic existing category')

    def test_fresh_migrated_database_is_accepted(self):
        with self.benchmark_environment(), patch.dict(os.environ, SARHAD_ISOLATED_DB_KIND='bench'):
            benchmark_core.require_fresh_benchmark()

    def test_optimized_python_keeps_requests_and_error_checks(self):
        code = textwrap.dedent('''
            import json
            from types import SimpleNamespace
            import django
            django.setup()
            from scripts.benchmark_core import measure

            class Client:
                def __init__(self):
                    self.gets = self.posts = 0
                    self.fail_reload = False
                def get(self, path):
                    self.gets += 1
                    return SimpleNamespace(status_code=500 if self.fail_reload and self.posts else 200)
                def post(self, path, data):
                    self.posts += 1
                    return SimpleNamespace(status_code=302)

            client = Client()
            item = (client, SimpleNamespace(pk='group'), SimpleNamespace(pk='student'), None)
            samples = measure(item, write=True)
            failing = Client()
            failing.fail_reload = True
            rejected = False
            try:
                measure((failing, *item[1:]), write=True)
            except RuntimeError:
                rejected = True
            print(json.dumps({'posts': client.posts, 'gets': client.gets,
                              'samples': len(samples), 'reload_error_rejected': rejected}))
        ''')
        result = subprocess.run([sys.executable, '-O', '-c', code], capture_output=True, text=True,
                                timeout=30, check=True)
        self.assertEqual(json.loads(result.stdout), {
            'posts': 6, 'gets': 7, 'samples': 6, 'reload_error_rejected': True})
