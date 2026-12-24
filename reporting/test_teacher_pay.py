"""The teacher's own payments and share (D60) always agree with what management posts to payroll."""
import uuid
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase, override_settings
from django.utils import timezone

from academics.models import Enrollment, LessonSession, Student
from billing import services as billing
from billing.models import Invoice

from . import payroll
from .teacher_pay import overview
from .tests import ReportingMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class TeacherPayTests(ReportingMixin, TestCase):
    def setUp(self):
        self.fixture()

    def look(self, teacher=None):
        return overview(teacher or self.teacher, self.month)

    def agrees(self):
        """The same numbers before and after posting, and the same as the management's report."""
        before = {who: self.look(who) for who in (self.teacher, self.other)}
        payroll.sync_payroll(actor=self.admin)
        report = {row['id']: row for row in self.report()['payroll']}
        for who, old in before.items():
            new, row = self.look(who), report[str(who.pk)]
            self.assertEqual((old['earned'], old['more'], old['balance']), (new['earned'], new['more'], new['balance']))
            self.assertEqual((new['earned'], new['given'], new['balance']), (row['accrued'], row['paid'], row['payable']))
        return before[self.teacher]

    def test_discounted_partial_payment(self):
        self.terms()
        self.setup_payment(amount=200000)
        pay = self.agrees()
        row = pay['groups'][0]['rows'][0]
        self.assertEqual((row['price'], row['discount'], row['due'], row['paid'], row['left'], row['state']),
            (500000, 50000, 450000, 200000, 250000, 'partial'))
        self.assertEqual((row['mine'], row['more']), (60000, 75000))  # 30% of what was paid and of what is left
        self.assertEqual((pay['earned'], pay['more'], pay['from_other'], pay['rates'], pay['unknown']), (60000, 75000, 0, ['30'], False))
        self.pay(amount=250000, invoice_id=Invoice.objects.get().pk)
        pay = self.agrees()
        self.assertEqual((pay['earned'], pay['more'], pay['count']['paid']), (135000, 0, 1))

    def test_refund_payout_and_two_teachers(self):
        self.agreement()
        self.agreement(teacher_id=self.other.pk, percentage=Decimal('33.33'))
        ids = list(LessonSession.objects.filter(group=self.group).order_by('local_date').values_list('pk', flat=True))[7:]
        LessonSession.objects.filter(pk__in=ids).update(teacher=self.other)
        invoice = self.issue()
        payment = self.pay(amount=199999, invoice_id=invoice.pk)
        self.agrees()
        billing.refund_payment(actor=self.admin, payment_id=payment.pk, amount=50001, paid_at=timezone.now(), reason='Sinov', key=uuid.uuid4())
        self.pay(amount=77777, invoice_id=invoice.pk)
        self.agrees()
        self.cash(kind='payout', teacher_id=self.teacher.pk, category='Maosh')
        pay = self.agrees()
        self.assertEqual((pay['given'], pay['balance']), (10000, pay['earned'] - 10000))

    def test_not_billed_yet_is_an_estimate_and_no_rate_is_said_aloud(self):
        pay = self.look()
        row = pay['groups'][0]['rows'][0]
        self.assertEqual((row['state'], row['due'], row['more'], pay['earned']), ('none', 500000, 0, 0))
        self.assertTrue(pay['unknown'])
        self.agreement()
        pay = self.look()
        self.assertEqual((pay['more'], pay['unknown']), (150000, False))
        LessonSession.objects.filter(group=self.group).update(billing_superseded=True)
        self.assertIsNone(self.look()['groups'][0]['rows'][0]['due'])

    def test_old_debt_and_other_month_payment_are_separate(self):
        self.agreement(start_date=self.month - timedelta(days=60))
        self.issue()
        old = (self.month - timedelta(days=1)).replace(day=1)
        lesson = LessonSession.objects.filter(group=self.group).first()
        LessonSession.objects.filter(pk=lesson.pk).update(local_date=old)
        late = Invoice.objects.create(enrollment=self.enrollment, billing_month=old, gross=100000, discount=0, net=100000, actor=self.admin,
            calculation={'eligible_ids': [str(lesson.pk)], 'monthly_price': 100000})
        pay = self.look()
        self.assertEqual(([row['left'] for row in pay['older']], pay['older_more'], pay['more']), ([100000], 30000, 180000))
        self.pay(amount=100000, invoice_id=late.pk)
        pay = self.agrees()
        self.assertEqual((pay['older'], pay['earned'], pay['from_rows'], pay['from_other']), ([], 30000, 0, 30000))

    def test_only_the_teachers_own_page(self):
        self.setup_payment()
        far = Student.objects.get(full_name='Foreign student')
        LessonSession.objects.create(group=self.foreign_group, teacher=self.other, room=LessonSession.objects.first().room,
            local_date=self.month, starts_at='11:00', ends_at='12:00')
        self.assertTrue(Enrollment.objects.filter(student=far, group=self.foreign_group).exists())
        self.login_as(self.teacher)
        for url in ('/reports/mine/', '/reports/mine/?month=bad', f'/reports/mine/?month={self.month}&teacher={self.other.pk}', '/profile/'):
            page = self.client.get(url)
            self.assertContains(page, '60\u202f000')
            self.assertNotContains(page, 'Foreign')
            self.assertContains(page, 'href="/reports/mine/"')  # the menu leads here from every page
        self.assertEqual(self.client.get('/reports/mine/', {'month': '2020-01-01'}).status_code, 200)
        self.login_as(self.other)
        self.assertContains(self.client.get('/reports/mine/'), 'Foreign student')
        self.assertNotContains(self.client.get('/reports/mine/'), 'Own student')
        self.login_as(self.admin)
        self.assertEqual(self.client.get('/reports/mine/').status_code, 403)
