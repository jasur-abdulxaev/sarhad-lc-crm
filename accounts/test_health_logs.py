from unittest.mock import patch

from django.db import OperationalError
from django.test import SimpleTestCase, override_settings


@override_settings(SECURE_SSL_REDIRECT=False)
class ReadinessLogTests(SimpleTestCase):
    def test_database_unavailable_is_logged_without_raw_driver_details(self):
        with patch('accounts.views.connection') as database:
            database.cursor.side_effect = OperationalError('synthetic driver detail')
            with self.assertLogs('accounts.views', level='WARNING') as events:
                response = self.client.get('/health/ready/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'unavailable'})
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        self.assertEqual(events.output, ['WARNING:accounts.views:database_readiness_unavailable'])
