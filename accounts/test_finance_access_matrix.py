from uuid import uuid4

from django.test import TestCase, override_settings
from django.urls import reverse
from django.urls.resolvers import URLPattern

from accounts.models import User
from billing.urls import urlpatterns as billing_urls
from reporting.urls import urlpatterns as report_urls
from reporting.reports import safe_cell


@override_settings(SECURE_SSL_REDIRECT=False)
class FinanceAccessMatrix(TestCase):
    def test_every_finance_route_rejects_teacher_get_and_post(self):
        teacher = User.objects.create_user(username='matrix-teacher', role=User.Role.TEACHER,
                                           must_change_password=False)
        self.client.force_login(teacher)
        session = self.client.session
        session['account_version'] = teacher.session_version
        session.save()
        for namespace, routes in (('billing', billing_urls), ('reports', report_urls)):
            for route in routes:
                self.assertIsInstance(route, URLPattern)
                params = {key: uuid4() for key in route.pattern.converters}
                with self.subTest(namespace=namespace, route=route.name):
                    path = reverse(f'{namespace}:{route.name}', kwargs=params)
                    if (namespace, route.name) == ('reports', 'mine'):
                        # D60: the only finance page for a teacher. Read only, own data (reporting.test_teacher_pay).
                        self.assertEqual(self.client.get(path).status_code, 200)
                        self.assertEqual(self.client.post(path, {}).status_code, 405)
                        continue
                    self.assertEqual(self.client.get(path).status_code, 403)
                    self.assertEqual(self.client.post(path, {}).status_code, 403)

    def test_formula_prefixes_are_escaped_in_csv_cells(self):
        for cell in ('=SUM(1, 2)', '+123', '-987', '@A1', '  =A1'):
            with self.subTest(cell=cell):
                self.assertEqual(safe_cell(cell), "'" + cell)
        self.assertEqual(safe_cell(-987), -987)
