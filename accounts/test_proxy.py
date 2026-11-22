from django.test import RequestFactory, SimpleTestCase, override_settings

from .middleware import TrustedProxyMiddleware


@override_settings(TRUSTED_PROXY_IPS=frozenset({'192.0.2.10'}))
class ProxyTrustTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.middleware = TrustedProxyMiddleware(lambda request: (request.is_secure(), request.META['REMOTE_ADDR']))

    def test_exact_proxy_can_supply_https_and_one_client_ip(self):
        request = self.factory.get('/', REMOTE_ADDR='192.0.2.10',
            HTTP_X_FORWARDED_PROTO='https', HTTP_X_FORWARDED_FOR='192.0.2.20')
        self.assertEqual(self.middleware(request), (True, '192.0.2.20'))

    def test_direct_request_uses_transport_and_peer(self):
        request = self.factory.get('/', secure=True, REMOTE_ADDR='192.0.2.20')
        self.assertEqual(self.middleware(request), (True, '192.0.2.20'))

    def test_untrusted_forwarding_is_discarded(self):
        request = self.factory.get('/', REMOTE_ADDR='192.0.2.20',
            HTTP_X_FORWARDED_PROTO='https', HTTP_X_FORWARDED_FOR='192.0.2.30')
        self.assertEqual(self.middleware(request), (False, '192.0.2.20'))
