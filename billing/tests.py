import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from decimal import Decimal
from threading import Barrier

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, transaction
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import AuditEvent, Enrollment, LessonSession, Room
from academics.services import Conflict
from academics.tests import DataMixin
from gamification.models import CoinEntry
from gamification.services import award
from . import invoicing, services
from .models import IdempotencyRecord, Invoice, Payment, Refund


class BillingMixin(DataMixin):
    def fixture(self):
        self.enrollment = Enrollment.objects.get(group=self.group, student=self.student)
        self.month = self.today.replace(day=1)
        self.enrollment.join_date = self.month
        self.enrollment.price_override = 500000
        self.enrollment.save()
        room = Room.objects.create(name='Billing room', capacity=8)
        for index in range(12):
            LessonSession.objects.create(group=self.group, teacher=self.teacher, room=room,
                local_date=self.month + timedelta(days=index), starts_at=time(9), ends_at=time(10))

    def terms(self, **kwargs):
        return services.create_terms(**{'actor': self.admin, 'enrollment_id': self.enrollment.pk,
            'start_month': self.month, 'end_month': self.month, 'monthly_price': 500000,
            'discount_kind': 'percent', 'discount_value': Decimal(10), 'reason': 'Sinov chegirma', 'key': uuid.uuid4(), **kwargs})

    def issue(self, **kwargs):
        preview = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        return invoicing.issue_invoice(**{'actor': self.admin, 'enrollment_id': self.enrollment.pk,
            'month': self.month, 'fingerprint': preview['fingerprint'], 'key': uuid.uuid4(), **kwargs})

    def pay(self, **kwargs):
        return services.receive_payment(**{'actor': self.admin, 'student_id': self.student.pk, 'amount': 450000,
            'method': 'cash', 'received_at': timezone.now(), 'key': uuid.uuid4(), **kwargs})


@override_settings(SECURE_SSL_REDIRECT=False)
class BillingTests(BillingMixin, TestCase):
    def setUp(self):
        self.fixture()

    def test_payment_search_finds_unenrolled_student_credit(self):
        from academics.models import Student
        student = Student.objects.create(internal_code='ADVANCE-ONLY', full_name='Advance before enrollment')
        payment = self.pay(student_id=student.pk, amount=100000)
        self.login_as(self.admin)
        for query in ['ADVANCE-ONLY', 'Advance before enrollment']:
            response = self.client.get('/billing/', {'q': query})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, str(payment.pk))
            self.assertNotContains(response, str(self.enrollment.pk))

    def test_partial_payment_refund_reconciliation(self):
        self.terms()
        invoice = self.issue()
        self.assertEqual((invoice.gross, invoice.discount, invoice.net), (500000, 50000, 450000))
        self.pay(amount=200000, invoice_id=invoice.pk)
        self.assertEqual(services.invoice_state(invoice)['status'], 'partial')
        payment = self.pay(amount=250000, invoice_id=invoice.pk)
        self.assertEqual(services.invoice_state(invoice)['debt'], 0)
        services.refund_payment(actor=self.admin, payment_id=payment.pk, amount=50000,
            paid_at=timezone.now(), reason='Sinov refund', key=uuid.uuid4())
        self.assertEqual(services.invoice_state(invoice)['debt'], 50000)
        self.assertEqual(services.total(Payment.objects.all()) - services.total(Refund.objects.all()), 400000)

    def test_credit_and_cross_student_block(self):
        self.terms()
        invoice = self.issue()
        payment = self.pay(amount=500000, invoice_id=invoice.pk)
        self.assertEqual((payment.amount, services.invoice_state(invoice)['paid']), (500000, 450000))
        self.assertEqual(services.available(payment), 50000)
        with self.assertRaises(ValidationError):
            services.allocate_credit(actor=self.admin, payment_id=payment.pk, invoice_id=invoice.pk, amount=1, key=uuid.uuid4())
        foreign_invoice = Invoice.objects.create(enrollment=Enrollment.objects.get(group=self.foreign_group),
            billing_month=self.month, gross=50000, discount=0, net=50000, calculation={}, actor=self.admin)
        with self.assertRaises(ValidationError):
            services.allocate_credit(actor=self.admin, payment_id=payment.pk, invoice_id=foreign_invoice.pk, amount=50000, key=uuid.uuid4())
        self.assertEqual(services.available(payment), 50000)

    def test_idempotency_payload_mismatch_and_audit(self):
        key, now = uuid.uuid4(), timezone.now()
        payment = self.pay(key=key, received_at=now)
        self.assertEqual(self.pay(key=key, received_at=now).pk, payment.pk)
        with self.assertRaises(Conflict):
            self.pay(key=key, received_at=now, amount=1)
        self.assertEqual(Payment.objects.count(), 1)
        self.assertEqual(AuditEvent.objects.filter(action='billing.payment').count(), 1)

    def test_invoice_idempotency_and_stale_preview(self):
        preview = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.terms()
        with self.assertRaises(Conflict):
            self.issue(fingerprint=preview['fingerprint'])
        key = uuid.uuid4()
        invoice = self.issue(key=key)
        self.assertEqual(self.issue(key=key).pk, invoice.pk)
        with self.assertRaises(Conflict):
            self.issue()
        self.assertEqual(Invoice.objects.count(), 1)

    def test_proration_rounding_and_freeze(self):
        self.terms(monthly_price=600000, discount_kind='none', discount_value=0)
        self.enrollment.join_date = self.month + timedelta(days=7)
        self.enrollment.save()
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.assertEqual(calculation['net'], 250000)
        self.assertFalse(Invoice.objects.exists())
        invoice = self.issue()
        self.assertEqual(invoice.net, 250000)
        services.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk,
            start_date=self.month + timedelta(days=7), end_date=self.month + timedelta(days=8), reason='Muzlatish', key=uuid.uuid4())
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.assertEqual(calculation['net'], 150000)
        self.assertEqual(invoicing.rounded(Decimal('2.5')), 3)
        self.assertEqual(invoicing.rounded(Decimal('2.49')), 2)
        self.enrollment.leave_date = self.month + timedelta(days=9)
        self.enrollment.save(update_fields=['leave_date'])
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.assertEqual(calculation['net'], 50000)
        invoice.refresh_from_db()
        self.assertEqual(invoice.net, 250000)
        self.assertEqual(services.invoice_state(invoice)['debt'], 250000)

    def test_paid_freeze_reprice_releases_credit_then_refund(self):
        invoice = self.issue()
        payment = self.pay(amount=500000, invoice_id=invoice.pk)
        services.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk,
            start_date=self.month, end_date=self.month + timedelta(days=5), reason='Muzlatish', key=uuid.uuid4())
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        kwargs = dict(actor=self.admin, invoice_id=invoice.pk, fingerprint=calculation['fingerprint'], reason='Muzlatish hisobi', key=uuid.uuid4())
        result = invoicing.reprice_invoice(**kwargs)
        self.assertEqual(invoicing.reprice_invoice(**kwargs).pk, result.pk)
        self.assertEqual(services.invoice_state(invoice), {'obligation': 250000, 'paid': 250000, 'debt': 0, 'status': 'paid'})
        self.assertEqual(services.available(payment), 250000)
        services.refund_payment(actor=self.admin, payment_id=payment.pk, amount=250000,
            paid_at=timezone.now(), reason='Avansni qaytarish', key=uuid.uuid4())
        self.assertEqual(services.invoice_state(invoice)['debt'], 0)
        self.assertEqual(services.available(payment), 0)
        invoice.refresh_from_db()
        self.assertEqual(invoice.net, 500000)

    def test_makeup_original_month_once_and_superseded_excluded(self):
        original = LessonSession.objects.filter(group=self.group).first()
        original.status = 'cancelled'
        original.save()
        next_month = (self.month.replace(day=28) + timedelta(days=4)).replace(day=1)
        LessonSession.objects.create(group=self.group, teacher=self.teacher, room=original.room,
            local_date=next_month, starts_at=time(9), ends_at=time(10), makeup_for=original)
        LessonSession.objects.create(group=self.group, teacher=self.teacher, room=original.room,
            local_date=self.month, starts_at=time(11), ends_at=time(12), status='cancelled', billing_superseded=True)
        result = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.assertEqual((result['total_lessons'], result['net']), (12, 500000))
        with self.assertRaises(ValidationError):
            invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=next_month)

    def test_terms_validation_replacement_snapshot(self):
        terms = self.terms()
        invoice = self.issue()
        for data in [{'discount_value': 101}, {'discount_kind': 'fixed', 'discount_value': 500001},
                     {'discount_kind': 'fixed', 'discount_value': Decimal('1.5')}, {}]:
            with self.assertRaises(ValidationError):
                self.terms(**data)
        self.terms(replace_id=terms.pk, expected_version=1, discount_kind='fixed', discount_value=50000)
        terms.refresh_from_db()
        self.assertFalse(terms.is_active)
        invoice.refresh_from_db()
        self.assertEqual(invoice.net, 450000)
        next_month = (self.month.replace(day=28) + timedelta(days=4)).replace(day=1)
        earlier_lesson = LessonSession.objects.filter(group=self.group).first()
        LessonSession.objects.create(group=self.group, teacher=self.teacher, room=earlier_lesson.room,
            local_date=next_month, starts_at=time(9), ends_at=time(10))
        self.terms(start_month=next_month, end_month=next_month, monthly_price=600000, discount_value=10)
        preview = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=next_month)
        new_invoice = self.issue(month=next_month, fingerprint=preview['fingerprint'])
        self.assertEqual((new_invoice.gross, new_invoice.net), (600000, 540000))
        invoice.refresh_from_db()
        self.assertEqual(invoice.net, 450000)

    def test_refund_limits_idempotency(self):
        payment = self.pay(amount=100)
        kwargs = dict(actor=self.admin, payment_id=payment.pk, amount=60, paid_at=timezone.now(), reason='Xato to‘lov', key=uuid.uuid4())
        refund = services.refund_payment(**kwargs)
        self.assertEqual(services.refund_payment(**kwargs).pk, refund.pk)
        with self.assertRaises(ValidationError):
            services.refund_payment(**{**kwargs, 'key': uuid.uuid4(), 'amount': 41})
        self.assertEqual(Refund.objects.count(), 1)

    def test_invalid_amount_and_audit_rollback(self):
        for amount in [0, -1, Decimal('1.5'), True, 10**13]:
            with self.assertRaises(ValidationError):
                self.pay(amount=amount)
        from unittest.mock import patch
        with patch('billing.services.AuditEvent.objects.create', side_effect=RuntimeError('audit unavailable')):
            with self.assertRaises(RuntimeError):
                self.pay()
        self.assertEqual(Payment.objects.count(), 0)
        self.assertEqual(IdempotencyRecord.objects.count(), 0)

    def test_db_history_immutable(self):
        invoice = self.issue()
        payment = self.pay()
        for qs, data in [(Invoice.objects.filter(pk=invoice.pk), {'net': 1}), (Payment.objects.filter(pk=payment.pk), {'amount': 1})]:
            with self.assertRaises(IntegrityError), transaction.atomic():
                qs.update(**data)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.filter(pk=payment.pk).delete()

    def test_future_naive_payment_and_no_due(self):
        for value in [timezone.now() + timedelta(days=1), datetime(2026, 1, 1)]:
            with self.assertRaises(ValidationError):
                self.pay(received_at=value)
        invoice = self.issue()
        self.assertEqual(services.invoice_state(invoice)['status'], 'unpaid')
        received = timezone.now() - timedelta(days=max(0, self.today.day - 10))
        self.pay(amount=200000, invoice_id=invoice.pk, received_at=received)
        self.assertEqual(services.invoice_state(invoice)['status'], 'partial')
        self.assertFalse(CoinEntry.objects.exists())
        key = uuid.uuid4()
        for _ in range(2):
            award(actor=self.admin, group_id=self.group.pk, student_id=self.student.pk, amount=10, key=key)
        self.assertEqual(CoinEntry.objects.get().amount, 10)
        self.assertEqual(AuditEvent.objects.filter(action='coin.award').count(), 1)

    def test_full_discount_zero_invoice_and_overdue(self):
        self.terms(discount_value=100)
        invoice = self.issue(due_date=self.today - timedelta(days=1))
        self.assertEqual(invoice.net, 0)
        self.assertEqual(services.invoice_state(invoice)['status'], 'paid')
        services.adjust_invoice(actor=self.admin, invoice_id=invoice.pk, amount=100,
            reason='Tuzatish', key=uuid.uuid4())
        self.assertEqual(services.invoice_state(invoice)['status'], 'overdue')

    def test_freeze_overlap_cancel_idempotency_and_no_history_edit(self):
        freeze = services.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk,
            start_date=self.month, end_date=self.month + timedelta(days=2), reason='Muzlatish', key=uuid.uuid4())
        with self.assertRaises(ValidationError):
            services.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk,
                start_date=self.month, end_date=self.month, reason='Takror', key=uuid.uuid4())
        with self.assertRaises(IntegrityError), transaction.atomic():
            type(freeze).objects.filter(pk=freeze.pk).update(end_date=self.month)
        kwargs = dict(actor=self.admin, freeze_id=freeze.pk, expected_version=1, reason='Xato sana', key=uuid.uuid4())
        services.cancel_freeze(**kwargs)
        services.cancel_freeze(**kwargs)
        self.assertEqual(invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)['eligible_lessons'], 12)

    def test_available_credit_allocation_success_and_duplicate(self):
        invoice, payment = self.issue(), self.pay(amount=500000)
        kwargs = dict(actor=self.admin, payment_id=payment.pk, invoice_id=invoice.pk, amount=300000, key=uuid.uuid4())
        result = services.allocate_credit(**kwargs)
        self.assertEqual(services.allocate_credit(**kwargs).pk, result.pk)
        self.assertEqual(services.available(payment), 200000)
        self.assertEqual(services.invoice_state(invoice)['debt'], 200000)

    def test_teacher_all_routes_and_services_denied(self):
        invoice, payment = self.issue(), self.pay()
        self.login_as(self.teacher)
        urls = ['/billing/', '/billing/invoices/new/', '/billing/payments/new/',
            f'/billing/enrollments/{self.enrollment.pk}/', f'/billing/enrollments/{self.enrollment.pk}/terms/',
            f'/billing/enrollments/{self.enrollment.pk}/freeze/', f'/billing/invoices/{invoice.pk}/',
            f'/billing/invoices/{invoice.pk}/adjust/', f'/billing/invoices/{invoice.pk}/reprice/',
            f'/billing/payments/{payment.pk}/', f'/billing/payments/{payment.pk}/allocate/', f'/billing/payments/{payment.pk}/refund/']
        for url in urls:
            for response in [self.client.get(url), self.client.post(url, {})]:
                self.assertEqual(response.status_code, 403, url)
                self.assertNotContains(response, '500000', status_code=403)
        with self.assertRaises(PermissionDenied):
            self.pay(actor=self.teacher)
        with self.assertRaises(PermissionDenied):
            invoicing.preview(actor=self.teacher, enrollment_id=self.enrollment.pk, month=self.month)

    def test_admin_preview_confirmation_csrf(self):
        self.login_as(self.admin)
        response = self.client.post(reverse('billing:issue'), {'enrollment_id': self.enrollment.pk, 'month': self.month})
        self.assertEqual(response.status_code, 200)
        token = response.context['token']
        self.assertEqual(Invoice.objects.count(), 0)
        response = self.client.post(reverse('billing:issue'), {'preview_token': token})
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(response.url), '500000')
        self.assertEqual(self.client.post(reverse('billing:issue'), {'preview_token': token}).status_code, 302)
        client = self.login_as(self.admin, Client(enforce_csrf_checks=True))
        self.assertEqual(client.post('/billing/payments/new/', {}).status_code, 403)

    def test_preview_token_tampering_and_teacher_cannot_unfreeze_replace(self):
        self.login_as(self.admin)
        response = self.client.post(reverse('billing:issue'), {'enrollment_id': self.enrollment.pk, 'month': self.month})
        token = response.context['token']
        self.assertEqual(self.client.post(reverse('billing:issue'), {'preview_token': token + 'tamper'}).status_code, 400)
        self.assertEqual(Invoice.objects.count(), 0)
        terms = self.terms()
        freeze = services.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk,
            start_date=self.month, end_date=self.month, reason='Sinov', key=uuid.uuid4())
        self.login_as(self.teacher)
        for url in [reverse('billing:terms-replace', args=[self.enrollment.pk, terms.pk]),
                    reverse('billing:unfreeze', args=[freeze.pk])]:
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, {}).status_code, 403)

    def test_absent_excused_do_not_reduce_fee(self):
        from academics.models import SessionRoster
        session = LessonSession.objects.filter(group=self.group).first()
        row = SessionRoster.objects.create(session=session, student=self.student, mark='absent')
        first = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        row.mark = 'excused'
        row.save()
        second = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        self.assertEqual((first['net'], second['net']), (500000, 500000))


class ParallelBillingTests(BillingMixin, TransactionTestCase):
    def setUp(self):
        self.setUpTestData()
        self.fixture()

    def parallel(self, callback, actors):
        barrier = Barrier(len(actors))

        def run(actor_id):
            from accounts.models import User
            close_old_connections()
            try:
                actor = User.objects.get(pk=actor_id)
                barrier.wait(timeout=10)
                return callback(actor)
            except (ValidationError, Conflict):
                return 'blocked'
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=len(actors)) as pool:
            return list(pool.map(run, [actor.pk for actor in actors]))

    def test_duplicate_payment_parallel(self):
        key, now = uuid.uuid4(), timezone.now()
        result = self.parallel(lambda actor: self.pay(actor=actor, key=key, received_at=now).pk, [self.admin, self.admin])
        self.assertEqual(result[0], result[1])
        self.assertEqual(Payment.objects.count(), 1)

    def test_overallocate_overrefund_parallel(self):
        invoice, payment = self.issue(), self.pay(amount=500000)
        result = self.parallel(lambda actor: services.allocate_credit(actor=actor, payment_id=payment.pk,
            invoice_id=invoice.pk, amount=400000, key=uuid.uuid4()).pk, [self.admin, self.owner])
        self.assertEqual(result.count('blocked'), 1)
        self.assertEqual(services.allocated(payment), 400000)
        result = self.parallel(lambda actor: services.refund_payment(actor=actor, payment_id=payment.pk,
            amount=400000, paid_at=timezone.now(), reason='Parallel refund', key=uuid.uuid4()).pk, [self.admin, self.owner])
        self.assertEqual(result.count('blocked'), 1)
        self.assertEqual(services.total(Refund.objects.all()), 400000)
        self.assertEqual(services.available(payment), 0)

    def test_invoice_unique_parallel(self):
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        result = self.parallel(lambda actor: invoicing.issue_invoice(actor=actor, enrollment_id=self.enrollment.pk,
            month=self.month, fingerprint=calculation['fingerprint'], key=uuid.uuid4()).pk, [self.admin, self.owner])
        self.assertEqual(result.count('blocked'), 1)
        self.assertEqual(Invoice.objects.count(), 1)
