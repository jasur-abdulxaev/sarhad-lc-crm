import csv
import io
import secrets
from datetime import time, timedelta
from decimal import Decimal
from uuid import uuid4

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts import services as accounts
from accounts.models import User
from academics import lessons, services as center
from academics.management.commands.seed_o02 import seed
from academics.models import Course, Group, Room, Student
from billing import invoicing, services as billing
from billing.models import EnrollmentFreeze, Invoice, Payment
from gamification import services as coins
from gamification.models import CoinWallet, Reward
from reporting import payroll, reports


@override_settings(SECURE_SSL_REDIRECT=False, OWNER_MFA_REQUIRED=False)
class O02RehearsalTests(TestCase):
    def test_seeded_training_and_five_exercise_outcomes(self):
        names = ['training-owner', 'training-admin', *(f'training-teacher-{i}' for i in range(1, 5))]
        passwords = {name: secrets.token_urlsafe(24) for name in names}
        seed(passwords)
        self.assertEqual((Course.objects.count(), Room.objects.count(), Group.objects.count(),
                          Student.objects.count(), User.objects.filter(role=User.Role.TEACHER).count()), (3, 4, 6, 40, 4))
        self.assertEqual(Student.objects.filter(status=Student.Status.ARCHIVED).count(), 1)
        self.assertEqual(EnrollmentFreeze.objects.filter(is_active=True).count(), 1)
        self.assertEqual(billing.invoice_state(Invoice.objects.get())['debt'], 300000)
        self.assertEqual(billing.available(Payment.objects.get(reference='Sun’iy avans')), 100000)

        today = lessons.tashkent_today()
        tomorrow = today + timedelta(days=1)
        month = today.replace(day=1)
        admin = User.objects.get(username='training-admin')
        self.assertEqual(self.client.post('/login/', {'username': admin.username,
                         'password': passwords[admin.username]}).status_code, 302)
        before = reports.month_report(actor=admin, month=month)['summary']
        teacher, password, group, room, student, enrollment = self.create_center(admin, today, tomorrow)
        self.check_teacher_and_attendance(admin, teacher, password, group, room, student, today, tomorrow)
        self.check_billing(admin, student, enrollment, month)
        self.check_reward(admin, student)
        self.check_reporting(admin, teacher, today, month, before)

    def create_center(self, admin, today, tomorrow):
        password = secrets.token_urlsafe(24)
        teacher = accounts.create_staff(actor=admin, username='uat-teacher', first_name='UAT',
                                        role=User.Role.TEACHER, password=password)
        self.assertTrue(teacher.must_change_password)
        course = center.save_record(actor=admin, model=Course, data={'name': 'UAT course', 'monthly_price': 500000})
        room = center.save_record(actor=admin, model=Room, data={'name': 'UAT room', 'capacity': 20})
        group = center.save_record(actor=admin, model=Group, data={'name': 'UAT group', 'course': course,
            'capacity': 20, 'monthly_price': 500000, 'start_date': today, 'status': 'active',
            'planned_weekdays': [today.weekday(), tomorrow.weekday()]})
        student = center.save_record(actor=admin, model=Student, data={'internal_code': 'UAT-001',
            'full_name': 'Synthetic Student', 'parent_contact_name': 'Synthetic Guardian',
            'parent_contact': '+999000000008'})
        center.add_assignment(actor=admin, group_id=group.pk, teacher=teacher, start_date=today)
        enrollment = center.add_enrollment(actor=admin, group_id=group.pk, student=student, join_date=today)
        return teacher, password, group, room, student, enrollment

    def check_teacher_and_attendance(self, admin, teacher, password, group, room, student, today, tomorrow):
        self.assertRedirects(self.client.post('/logout/'), '/login/', fetch_redirect_response=False)
        self.client.post('/login/', {'username': teacher.username, 'password': password})
        self.assertRedirects(self.client.get('/'), '/password/', fetch_redirect_response=False)
        new_password = secrets.token_urlsafe(24)
        self.assertEqual(self.client.post('/password/', {
            'old_password': password, 'new_password1': new_password, 'new_password2': new_password,
        }).status_code, 302)
        teacher.refresh_from_db()
        self.assertFalse(teacher.must_change_password)
        scoped = reverse('academics:teaching-group', args=[group.pk])
        self.assertEqual(self.client.get(scoped).status_code, 200)
        payload = {'action': 'coin', 'student_id': str(student.pk), 'amount': 100, 'key': str(uuid4())}
        self.assertEqual(self.client.post(scoped, payload).status_code, 302)
        self.assertEqual(CoinWallet.objects.get(student=student).balance, 100)
        for url in ['/billing/', '/reports/', '/reports/export.csv', '/reports/payroll/', '/reports/agreements/']:
            self.assertEqual(self.client.get(url).status_code, 403)
        foreign = Group.objects.exclude(pk=group.pk).first()
        self.assertEqual(self.client.get(reverse('academics:teaching-group', args=[foreign.pk])).status_code, 404)

        sessions = [lessons.create_session(actor=admin, group_id=group.pk, room_id=room.pk, local_date=day,
                    starts_at=time(9), ends_at=time(10)) for day in (today, tomorrow)]
        payload = {'action': 'mark', 'lesson_id': str(sessions[0].pk), 'student_id': str(student.pk)}
        for version, mark in enumerate(('present', 'unmarked', 'absent', 'unmarked', 'present'), 1):
            self.assertEqual(self.client.post(scoped, {**payload, 'expected_version': version, 'mark': mark}).status_code, 302)
            self.assertEqual(sessions[0].roster.get(student=student).mark, mark)
        response = self.client.post(scoped, {**payload, 'lesson_id': str(sessions[1].pk),
                                            'expected_version': 1, 'mark': 'present'})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(sessions[1].roster.get(student=student).mark, 'unmarked')

    def check_billing(self, admin, student, enrollment, month):
        billing.create_terms(actor=admin, enrollment_id=enrollment.pk, start_month=month, end_month=month,
            monthly_price=500000, discount_kind='percent', discount_value=Decimal(10), reason='Synthetic O02', key=uuid4())
        preview = invoicing.preview(actor=admin, enrollment_id=enrollment.pk, month=month)
        invoice = invoicing.issue_invoice(actor=admin, enrollment_id=enrollment.pk, month=month,
                                         fingerprint=preview['fingerprint'], key=uuid4())
        self.assertEqual((invoice.gross, invoice.discount, invoice.net), (500000, 50000, 450000))
        for amount in (200000, 250000):
            payment = billing.receive_payment(actor=admin, student_id=student.pk, invoice_id=invoice.pk,
                amount=amount, method='cash', received_at=timezone.now(), key=uuid4())
        self.assertEqual(billing.invoice_state(invoice)['debt'], 0)
        billing.refund_payment(actor=admin, payment_id=payment.pk, amount=50000, paid_at=timezone.now(),
                              reason='Synthetic O02', key=uuid4())
        self.assertEqual(billing.invoice_state(invoice)['debt'], 50000)
        self.assertTrue(Payment.objects.filter(pk=payment.pk, amount=250000).exists())

    def check_reward(self, admin, student):
        reward = coins.save_catalog(actor=admin, model=Reward, data={
            'name': 'UAT notebook', 'coin_price': 80, 'stock': 1, 'is_active': True}, key=uuid4(), reason='Synthetic O02')
        redemption = coins.redeem(actor=admin, student_id=student.pk, reward_id=reward.pk,
                                  quantity=1, reason='Synthetic O02', key=uuid4())
        reward.refresh_from_db()
        self.assertEqual((CoinWallet.objects.get(student=student).balance, reward.stock), (20, 0))
        key = uuid4()
        for _ in range(2):
            coins.cancel_redemption(actor=admin, redemption_id=redemption.pk, reason='Synthetic O02', key=key)
        reward.refresh_from_db()
        self.assertEqual((CoinWallet.objects.get(student=student).balance, reward.stock), (100, 1))

    def check_reporting(self, admin, teacher, today, month, before):
        payroll.create_agreement(actor=admin, teacher_id=teacher.pk, percentage=Decimal(30),
                                 start_date=today, end_date=None, reason='Synthetic O02', key=uuid4())
        payroll.sync_payroll(actor=admin)
        self.assertEqual(payroll.payable(teacher.pk, timezone.now()), 120000)
        for kind, amount, teacher_id in [('payout', 100000, teacher.pk), ('expense', 10000, None)]:
            payroll.record_cash(actor=admin, kind=kind, teacher_id=teacher_id, amount=amount, paid_at=timezone.now(),
                                category='Synthetic O02', reason='Synthetic O02', key=uuid4())
        self.assertEqual(payroll.payable(teacher.pk, timezone.now()), 20000)
        body = reports.month_report(actor=admin, month=month)
        expected = {'net_receipts': 400000, 'payouts': 100000, 'expenses': 10000, 'net_cash_movement': 290000}
        self.assertEqual({field: body['summary'][field] - before[field] for field in expected}, expected)
        snapshot = reports.snapshot(actor=admin, month=month, fingerprint=body['fingerprint'],
                                    reason='Synthetic O02', key=uuid4())
        rows = csv.reader(io.StringIO(reports.export_csv(snapshot.body).lstrip('\ufeff')))
        written = {row[1]: int(row[2]) for row in rows if row[0] == 'Jami'}
        self.assertEqual({field: written[field] for field in expected}, {field: body['summary'][field] for field in expected})
