from unittest.mock import patch

from django.db import DatabaseError
from django.test import TestCase, override_settings


@override_settings(SECURE_SSL_REDIRECT=True)
class DeploymentReadinessTests(TestCase):
    def test_loopback_readiness_checks_database_and_migrations(self):
        response = self.client.get('/readyz/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ready'})
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertEqual(self.client.get('/healthz/', secure=True).json(), {'status': 'ok'})

    def test_pending_migrations_are_not_ready(self):
        with patch('accounts.views.MigrationExecutor') as executor:
            executor.return_value.migration_plan.return_value = [object()]
            response = self.client.get('/readyz/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'unavailable'})

    def test_failed_database_is_not_ready_and_logs_are_sanitized(self):
        with (patch('accounts.views.connection.cursor', side_effect=DatabaseError('private detail')),
              self.assertLogs('accounts.views', level='WARNING') as log):
            response = self.client.get('/readyz/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'unavailable'})
        self.assertEqual(log.output, ['WARNING:accounts.views:database_readiness_unavailable'])
