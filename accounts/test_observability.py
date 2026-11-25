import json

from django.test import TestCase, override_settings

from config.observability import scrub_sentry


@override_settings(SECURE_SSL_REDIRECT=False)
class TelemetryTests(TestCase):
    def test_operational_event_excludes_request_and_path_values(self):
        with self.assertLogs('sarhad.telemetry', level='INFO') as logs:
            response = self.client.get('/healthz/?name=student-sensitive-value')
        entry = json.loads(logs.records[0].message)
        self.assertEqual(entry['route'], 'healthz')
        self.assertEqual(entry['status'], 200)
        self.assertEqual(response['X-Request-ID'], entry['request_id'])
        self.assertNotIn('student-sensitive-value', logs.records[0].message)

    def test_sentry_drops_finance_request_and_locals(self):
        event = {'event_id': 'synthetic', 'user': {'id': 'student-sensitive-value'},
                 'request': {'data': {'amount': 1234567}},
                 'exception': {'values': [{'type': 'RuntimeError', 'value': 'student-sensitive-value',
                     'stacktrace': {'frames': [{'filename': '/path/private/services.py', 'function': 'service',
                                               'lineno': 3, 'vars': {'amount': 1234567}}]}}]}}
        clean = scrub_sentry(event, {})
        self.assertEqual(clean['exception']['values'][0]['stacktrace']['frames'],
                         [{'filename': 'services.py', 'function': 'service', 'lineno': 3}])
        serialized = json.dumps(clean)
        for value in ('student-sensitive-value', '1234567', '/path/private'):
            self.assertNotIn(value, serialized)
        self.assertIsNone(scrub_sentry({'message': 'student-sensitive-value'}, {}))
