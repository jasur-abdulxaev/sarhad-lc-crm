import json
from unittest.mock import patch

import sentry_sdk

from django.test import Client, SimpleTestCase, override_settings
from django.urls import path
from sentry_sdk.transport import Transport

from config.observability import SecurityFormatter, configure_sentry, scrub_sentry


@override_settings(SECURE_SSL_REDIRECT=False)
class TelemetryTests(SimpleTestCase):
    def test_operational_event_excludes_request_and_path_values(self):
        with self.assertLogs('sarhad.telemetry', level='INFO') as logs:
            response = self.client.get('/healthz/?name=student-sensitive-value')
        entry = json.loads(logs.records[0].message)
        self.assertEqual(entry['route'], 'healthz')
        self.assertEqual(entry['status'], 200)
        self.assertEqual(response['X-Request-ID'], entry['request_id'])
        self.assertNotIn('student-sensitive-value', logs.records[0].message)

    @override_settings(ALLOWED_HOSTS=['testserver'])
    def test_security_event_keeps_only_allowlisted_fields(self):
        with self.assertLogs('django.security', level='WARNING') as logs:
            self.client.get('/healthz/?name=student-sensitive-value', HTTP_HOST='student-sensitive-value.example',
                            REMOTE_ADDR='203.0.113.7')
        line = SecurityFormatter().format(logs.records[0])
        entry = json.loads(line)
        self.assertEqual((entry['event'], entry['type'], entry['client_ip'], entry['status']),
                         ('security', 'django.security.DisallowedHost', '203.0.113.7', 400))
        self.assertNotIn('student-sensitive-value', line)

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


class MemoryTransport(Transport):
    def __init__(self):
        super().__init__()
        self.events = []

    def capture_envelope(self, envelope):
        if event := envelope.get_event():
            self.events.append(event)


def telemetry_fixture_error(_request, identifier):
    private_local = 'synthetic-private-local:' + identifier
    raise RuntimeError(private_local)


urlpatterns = [path('synthetic/<str:identifier>/', telemetry_fixture_error, name='telemetry_fixture_error')]


@override_settings(ROOT_URLCONF=__name__, SECURE_SSL_REDIRECT=False, DEBUG=False)
class SentryIntegrationTests(SimpleTestCase):
    def test_django_500_sends_only_allowlisted_event(self):
        transport = MemoryTransport()
        actual_init = sentry_sdk.init
        with sentry_sdk.isolation_scope() as scope, patch.dict(
            'os.environ', {'SENTRY_DSN': 'https://public@example.invalid/1'},
        ), patch.object(sentry_sdk, 'init', side_effect=lambda **options: actual_init(transport=transport, **options)):
            previous_client = sentry_sdk.get_global_scope().get_client()
            self.addCleanup(sentry_sdk.get_global_scope().set_client, previous_client)
            configure_sentry()
            scope.set_tag('private', 'synthetic-private-tag')
            client = Client(raise_request_exception=False)
            client.cookies['demo'] = 'synthetic-private-cookie'
            with self.assertLogs('sarhad.telemetry', level='INFO') as logs:
                response = client.post('/synthetic/synthetic-private-path/?q=synthetic-private-query',
                                       {'sample': 'synthetic-private-body'})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(len(transport.events), 1)
        event = transport.events[0]
        self.assertEqual(event['exception']['values'][-1]['type'], 'RuntimeError')
        self.assertLessEqual(set(event), {'platform', 'level', 'exception', 'event_id', 'timestamp'})
        log = json.loads(logs.records[0].message)
        self.assertEqual(log['route'], 'telemetry_fixture_error')
        self.assertEqual(response['X-Request-ID'], log['request_id'])
        self.assertNotIn('synthetic-private-', json.dumps([event, log]))
