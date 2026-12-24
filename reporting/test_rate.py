"""A teacher's percentage: entered once with the account, changed only by the owner (D63)."""
import uuid
from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings

from accounts.models import User
from academics.models import AuditEvent, LessonSession

from . import payroll
from .models import SalaryAgreement
from .teacher_pay import overview
from .tests import ReportingMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class RateTests(ReportingMixin, TestCase):
    def setUp(self):
        self.fixture()
        self.url = f'/reports/rate/{self.teacher.pk}/'

    def change(self, percentage, actor=None, **extra):
        return payroll.set_rate(**{'actor': actor or self.owner, 'teacher_id': self.teacher.pk, 'percentage': Decimal(percentage),
            'start_date': self.today + timedelta(days=1), 'key': uuid.uuid4(), **extra})

    def post(self, percentage, **extra):
        return self.client.post(self.url, {'key': uuid.uuid4(), 'percentage': percentage, **extra})

    def test_rate_is_asked_with_the_account(self):
        self.login_as(self.admin)
        data = {'username': 'yangi-ustoz', 'first_name': 'Laylo', 'role': 'TEACHER', 'password': 'Vaqtinchalik-parol-2026'}
        for bad in ('', '101', '-1', 'x'):
            self.assertEqual(self.client.post('/staff/create/', {**data, 'percentage': bad}).status_code, 200)
        self.assertFalse(User.objects.filter(username='yangi-ustoz').exists())
        self.assertEqual(self.client.post('/staff/create/', {**data, 'percentage': '42.5'}).status_code, 302)
        row = SalaryAgreement.objects.get(teacher__username='yangi-ustoz')
        self.assertEqual((row.percentage, row.start_date, row.end_date, row.actor), (Decimal('42.5'), self.month, None, self.admin))
        self.login_as(self.owner)
        self.assertEqual(self.client.post('/staff/create/', {**data, 'username': 'yangi-admin', 'role': 'ADMIN'}).status_code, 302)
        self.assertEqual(SalaryAgreement.objects.count(), 1)

    def test_admin_enters_once_and_cannot_change(self):
        early = LessonSession.objects.filter(group=self.group).earliest('local_date')
        LessonSession.objects.filter(pk=early.pk).update(local_date=self.month - timedelta(days=40))
        self.login_as(self.admin)
        self.assertContains(self.client.get('/center/teachers/'), self.url)
        self.assertNotContains(self.client.get(self.url), 'start_date')
        self.assertRedirects(self.post(40), '/center/teachers/')
        row = SalaryAgreement.objects.get()
        self.assertEqual((row.percentage, row.start_date), (40, self.month - timedelta(days=40)))  # every lesson so far
        page = self.client.get('/center/teachers/')
        self.assertContains(page, '40%')
        self.assertNotContains(page, self.url)
        self.assertEqual((self.client.get(self.url).status_code, self.post(90, start_date=self.today + timedelta(days=1)).status_code), (403, 403))
        for path in ('/reports/agreements/new/', f'/reports/agreements/{row.pk}/close/'):
            self.assertEqual((self.client.get(path).status_code, self.client.post(path, {}).status_code), (403, 403))
        with self.assertRaises(PermissionDenied):
            self.change(90, actor=self.admin)
        with self.assertRaises(PermissionDenied):
            self.agreement(percentage=90, start_date=self.today + timedelta(days=400))
        with self.assertRaises(PermissionDenied):
            payroll.close_agreement(actor=self.admin, agreement_id=row.pk, end_date=self.today, expected_version=1, reason='x', key=uuid.uuid4())
        self.assertEqual(SalaryAgreement.objects.get().percentage, 40)

    def test_owner_changes_only_future_lessons(self):
        self.setup_payment(amount=200000)
        before = overview(self.teacher, self.month)['earned']
        self.login_as(self.owner)
        self.assertContains(self.client.get('/center/teachers/'), self.url)
        self.assertContains(self.client.get(self.url), 'value="30"')
        self.assertEqual(self.post(45, start_date=self.today).status_code, 400)
        self.assertEqual(SalaryAgreement.objects.count(), 1)
        self.assertRedirects(self.post(45, start_date=self.today + timedelta(days=1)), '/center/teachers/')
        old, new = SalaryAgreement.objects.order_by('start_date')
        self.assertEqual((old.percentage, old.end_date, new.percentage, new.start_date, new.end_date),
            (30, self.today, 45, self.today + timedelta(days=1), None))
        self.assertTrue(AuditEvent.objects.filter(entity_id=new.pk, actor=self.owner).exists())
        self.assertContains(self.client.get('/center/teachers/'), 'dan 45%')
        done = LessonSession.objects.filter(group=self.group, local_date__gt=self.today).count()
        if not done:  # every lesson of the month is over, so nothing already earned may move
            self.assertEqual(overview(self.teacher, self.month)['earned'], before)

    def test_change_twice_and_repeat(self):
        self.change(30, actor=self.admin)
        new = self.change(45)
        self.assertEqual(self.change(45), new)  # the button was pressed twice
        with self.assertRaises(ValidationError):
            self.change(50)  # tomorrow is already taken
        last = self.change(50, start_date=self.today + timedelta(days=2))
        self.assertEqual([(row.percentage, row.end_date) for row in SalaryAgreement.objects.order_by('start_date')],
            [(30, self.today), (45, self.today + timedelta(days=1)), (50, None)])
        self.assertIsNone(last.end_date)
