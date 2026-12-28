import csv
import io
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone as dt_timezone
from decimal import Decimal
from threading import Barrier, Event
from unittest import skipUnless
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.utils import timezone

from academics.models import LessonSession, SessionRoster
from academics.services import Conflict
from billing import services as billing
from billing.tests import BillingMixin
from . import payroll, reports
from .models import CashEntry, PayrollLine, PayrollPosition, PayrollSource, ReportSnapshot, SalaryAgreement


class ReportingMixin(BillingMixin):
    def agreement(self, **kwargs):
        return payroll.create_agreement(**{'actor': self.admin, 'teacher_id': self.teacher.pk,
            'percentage': Decimal(30), 'start_date': self.month, 'end_date': None,
            'reason': 'Sun’iy kelishuv', 'key': uuid.uuid4(), **kwargs})

    def setup_payment(self, amount=200000):
        self.agreement()
        invoice = self.issue()
        payment = self.pay(amount=amount, invoice_id=invoice.pk)
        return invoice, payment

    def report(self):
        return reports.month_report(actor=self.admin, month=self.month)

    def cash(self, **kwargs):
        return payroll.record_cash(**{'actor': self.admin, 'kind': 'expense', 'amount': 10000,
            'paid_at': timezone.now(), 'category': 'Sun’iy xarajat', 'reason': 'Sinov', 'key': uuid.uuid4(), **kwargs})


@override_settings(SECURE_SSL_REDIRECT=False)
class ReportingTests(ReportingMixin, TestCase):
    def setUp(self):
        self.fixture()

    def test_snapshot_errors_are_4xx_for_html_and_csv(self):
        self.login_as(self.admin)
        for url in ('/reports/', '/reports/export.csv'):
            self.assertEqual(self.client.get(url, {'snapshot': 'invalid'}).status_code, 400)
            self.assertEqual(self.client.get(url, {'snapshot': uuid.uuid4()}).status_code, 404)

    def test_legacy_attendance_is_folded_into_current_report_buckets(self):
        session = LessonSession.objects.filter(group=self.group).earliest('local_date')
        roster = SessionRoster.objects.create(session=session, student=self.student, mark='late')
        self.assertEqual(self.report()['attendance'], {
            'present': 1, 'absent': 0, 'unmarked': 0, 'completeness': 100, 'percent': 100,
        })
        roster.mark = 'excused'
        roster.save(update_fields=['mark'])
        self.assertEqual(self.report()['attendance'], {
            'present': 0, 'absent': 1, 'unmarked': 0, 'completeness': 100, 'percent': 0,
        })

    def test_actual_receipts_percentage_and_idempotent_sync(self):
        self.setup_payment()
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 60000)
        count = PayrollSource.objects.count()
        payroll.sync_payroll(actor=self.owner)
        self.assertEqual(PayrollSource.objects.count(), count)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 60000)
        position = PayrollPosition.objects.get()
        self.assertEqual(position.remaining, 200000)
        self.assertEqual(position.weights[0]['rate'], '30.00')
        self.assertTrue(PayrollSource.objects.get(kind='allocation').details['positions'])

    def test_teacher_change_individual_percentages_by_lesson(self):
        self.agreement()
        self.agreement(teacher_id=self.other.pk, percentage=50)
        ids = list(LessonSession.objects.filter(group=self.group).order_by('local_date').values_list('pk', flat=True))[6:]
        LessonSession.objects.filter(pk__in=ids).update(teacher=self.other)
        invoice = self.issue()
        self.pay(amount=200000, invoice_id=invoice.pk)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.teacher)), 30000)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.other)), 50000)

    def test_credit_waits_for_allocation_then_accrues(self):
        self.agreement()
        payment = self.pay(amount=200000)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(PayrollLine.objects.count(), 0)
        invoice = self.issue()
        billing.allocate_credit(actor=self.admin, payment_id=payment.pk, invoice_id=invoice.pk, amount=100000, key=uuid.uuid4())
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 30000)

    def test_refund_cannot_reverse_next_month_allocation(self):
        self.agreement()
        invoice = self.issue()
        boundary, _ = reports.bounds(self.month)
        previous = (self.month - timedelta(days=1)).replace(day=1)
        payment = self.pay(amount=200000, received_at=boundary - timedelta(days=2))
        with patch('django.utils.timezone.now', return_value=boundary + timedelta(minutes=10)):
            allocation = billing.allocate_credit(actor=self.admin, payment_id=payment.pk, invoice_id=invoice.pk,
                amount=200000, key=uuid.uuid4())
            refund = dict(actor=self.admin, payment_id=payment.pk, amount=50000, reason='Sinov', key=uuid.uuid4())
            with self.assertRaises(ValidationError):
                billing.refund_payment(**refund, paid_at=boundary - timedelta(seconds=1))
            self.assertFalse(payment.refunds.exists())
            self.assertFalse(allocation.reversals.exists())
            closed = reports.month_report(actor=self.admin, month=previous)
            self.assertEqual(closed['summary']['credit'], 200000)
            self.assertEqual(closed['summary']['refunds'], 0)
            billing.refund_payment(**refund, paid_at=allocation.effective_at)
            payroll.sync_payroll(actor=self.admin)
            self.assertEqual(billing.total(PayrollLine.objects.all()), 45000)
        with patch('django.utils.timezone.now', return_value=boundary + timedelta(minutes=11)):
            self.assertEqual(self.report()['summary']['refunds'], 50000)
            self.assertEqual(billing.invoice_state(invoice)['debt'], invoice.net - 150000)

    def test_late_receipt_belongs_to_received_month(self):
        self.agreement()
        invoice = self.issue()
        next_month = (self.month.replace(day=28) + timedelta(days=4)).replace(day=1)
        next_instant = datetime.combine(next_month, datetime.min.time(), dt_timezone.utc) + timedelta(hours=1)
        with patch('django.utils.timezone.now', return_value=next_instant):
            self.pay(amount=200000, invoice_id=invoice.pk, received_at=next_instant)
            payroll.sync_payroll(actor=self.admin)
            self.assertEqual(reports.month_report(actor=self.admin, month=next_month)['payroll'][0]['paid'], 0)
        line = PayrollLine.objects.get()
        self.assertEqual(line.source.effective_at, next_instant)

    def test_refund_after_payout_creates_current_correction_debt(self):
        invoice, payment = self.setup_payment()
        payroll.sync_payroll(actor=self.admin)
        self.cash(kind='payout', teacher_id=self.teacher.pk, amount=60000)
        billing.refund_payment(actor=self.admin, payment_id=payment.pk, amount=50000,
            paid_at=timezone.now(), reason='Sun’iy refund', key=uuid.uuid4())
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 45000)
        self.assertEqual(payroll.payable(self.teacher.pk, timezone.now()), -15000)
        with self.assertRaises(ValidationError):
            self.cash(kind='payout', teacher_id=self.teacher.pk, amount=1)
        self.pay(amount=50000, invoice_id=invoice.pk)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(payroll.payable(self.teacher.pk, timezone.now()), 0)

    def test_freeze_reprice_moves_distribution_without_rewriting_lines(self):
        self.agreement()
        self.agreement(teacher_id=self.other.pk, percentage=50)
        ids = list(LessonSession.objects.filter(group=self.group).order_by('local_date').values_list('pk', flat=True))[6:]
        LessonSession.objects.filter(pk__in=ids).update(teacher=self.other)
        invoice = self.issue()
        self.pay(amount=500000, invoice_id=invoice.pk)
        payroll.sync_payroll(actor=self.admin)
        before = dict(PayrollLine.objects.values_list('pk', 'amount'))
        billing.freeze_enrollment(actor=self.admin, enrollment_id=self.enrollment.pk, start_date=self.month,
            end_date=self.month + timedelta(days=5), reason='Muzlatish', key=uuid.uuid4())
        from billing import invoicing
        calculation = invoicing.preview(actor=self.admin, enrollment_id=self.enrollment.pk, month=self.month)
        invoicing.reprice_invoice(actor=self.admin, invoice_id=invoice.pk, fingerprint=calculation['fingerprint'],
            reason='Muzlatish', key=uuid.uuid4())
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.teacher)), 0)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.other)), 125000)
        for pk, amount in before.items():
            self.assertEqual(PayrollLine.objects.get(pk=pk).amount, amount)

    def test_missing_rate_stops_only_that_teacher(self):
        lessons = LessonSession.objects.filter(group=self.group)
        LessonSession.objects.filter(pk__in=list(lessons.values_list('pk', flat=True)[:lessons.count() // 2])).update(teacher=self.other)
        self.setup_payment()  # only one of the two teachers has a percentage
        payroll.sync_payroll(actor=self.admin)
        mine = billing.total(PayrollLine.objects.filter(teacher=self.teacher))
        self.assertGreater(mine, 0)
        self.assertFalse(PayrollLine.objects.filter(teacher=self.other).exists())
        no_rate = {row['id']: row['no_rate'] for row in self.report()['payroll']}
        self.assertEqual((no_rate[str(self.teacher.pk)], no_rate[str(self.other.pk)]), (False, True))
        with self.assertRaises(ValidationError):
            self.cash(kind='payout', teacher_id=self.other.pk, amount=1)
        self.cash(kind='payout', teacher_id=self.teacher.pk, amount=mine)
        self.agreement(teacher_id=self.other.pk)
        payroll.sync_payroll(actor=self.admin)  # the late percentage brings the whole share
        self.assertEqual(billing.total(PayrollLine.objects.all()), 60000)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.teacher)), mine)
        self.assertFalse(any(row['no_rate'] for row in self.report()['payroll']))

    def test_old_history_is_not_read_again(self):
        self.setup_payment()
        self.assertEqual(self.report()['payroll_pending'], 2)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(self.report()['payroll_pending'], 0)
        with patch('reporting.payroll.weights_for', side_effect=AssertionError('read again')):
            self.assertEqual(payroll.sync_payroll(actor=self.admin), 0)

    def test_report_shows_how_many_coins_each_person_gave(self):
        from gamification import services as coins
        rows = [coins.award(actor=self.teacher, group_id=self.group.pk, student_id=self.student.pk, amount=amount, reason='Sinov',
            key=uuid.uuid4()) for amount in (5, 7, 9)]
        coins.reverse_award(actor=self.admin, entry_id=rows[0].pk, reason='Xato', key=uuid.uuid4())
        body = self.report()
        self.assertEqual([(row['times'], row['given'], row['returned']) for row in body['coin_givers']], [(3, 16, 5)])
        self.assertIn('Coin bergan', reports.export_csv(body))
        self.login_as(self.admin)
        self.assertContains(self.client.get('/reports/'), 'Kim qancha coin berdi')

    def test_rounding_total_and_partial_refund_no_drift(self):
        shares = payroll.shares_for(1, [{'teacher': 'a', 'rate': '100'}, {'teacher': 'b', 'rate': '100'}])
        self.assertEqual(sum(shares.values()), 1)
        _, payment = self.setup_payment(amount=5)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 2)
        billing.refund_payment(actor=self.admin, payment_id=payment.pk, amount=1,
            paid_at=timezone.now(), reason='Sinov', key=uuid.uuid4())
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 1)

    def test_makeup_keeps_original_teacher_and_original_date_rate(self):
        self.setup_payment()
        original = LessonSession.objects.filter(group=self.group).first()
        original.status = 'cancelled'
        original.save()
        LessonSession.objects.create(group=self.group, teacher=self.other, room=original.room,
            local_date=self.today, starts_at=original.starts_at, ends_at=original.ends_at, makeup_for=original)
        payroll.sync_payroll(actor=self.admin)
        self.assertEqual(billing.total(PayrollLine.objects.filter(teacher=self.teacher)), 60000)
        self.assertEqual(PayrollLine.objects.filter(teacher=self.other).count(), 0)

    def test_agreement_overlap_close_and_immutable_percentage(self):
        agreement = self.agreement()
        with self.assertRaises(ValidationError):
            self.agreement(actor=self.owner, percentage=20)
        with self.assertRaises(IntegrityError), transaction.atomic():
            SalaryAgreement.objects.filter(pk=agreement.pk).update(percentage=40)
        payroll.close_agreement(actor=self.owner, agreement_id=agreement.pk, end_date=self.today,
            expected_version=1, reason='Yangi foiz', key=uuid.uuid4())
        self.agreement(actor=self.owner, start_date=self.today + timedelta(days=1), percentage=40)
        self.assertEqual(SalaryAgreement.objects.count(), 2)

    def test_report_cash_is_not_accrual_and_csv_matches(self):
        self.setup_payment()
        payroll.sync_payroll(actor=self.admin)
        body = self.report()
        self.assertEqual(body['summary']['collected'], 200000)
        self.assertEqual(body['summary']['net_cash_movement'], 200000)
        self.assertEqual(body['summary']['payouts'], 0)
        self.cash(kind='payout', teacher_id=self.teacher.pk, amount=50000)
        self.cash(amount=10000)
        body = self.report()
        self.assertEqual(body['summary']['net_cash_movement'], 140000)
        self.assertEqual(body['summary']['debt'], 300000)
        rows = list(csv.reader(io.StringIO(reports.export_csv(body).lstrip('\ufeff'))))
        metrics = {row[1]: int(row[2]) for row in rows if row[0] == 'Jami'}
        self.assertEqual(metrics, body['summary'])

    def test_csv_injection_and_snapshot_versions(self):
        self.setup_payment()
        self.student.full_name = '=HYPERLINK("bad")'
        self.student.save()
        body = self.report()
        self.assertIn("'=HYPERLINK", reports.export_csv(body))
        kwargs = dict(actor=self.admin, month=self.month, fingerprint=body['fingerprint'], reason='Oy nusxasi', key=uuid.uuid4())
        first = reports.snapshot(**kwargs)
        self.assertEqual(reports.snapshot(**kwargs).pk, first.pk)
        self.cash(amount=1000)
        with self.assertRaises(Conflict):
            reports.snapshot(**{**kwargs, 'key': uuid.uuid4()})
        second_body = self.report()
        second = reports.snapshot(**{**kwargs, 'key': uuid.uuid4(), 'fingerprint': second_body['fingerprint'], 'reason': 'Yangi tuzatish'})
        self.assertEqual((first.version, second.version), (1, 2))
        first.refresh_from_db()
        self.assertEqual(first.body['summary']['expenses'], 0)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ReportSnapshot.objects.filter(pk=first.pk).update(reason='Yashirin tahrir')

    def test_earlier_dated_payout_cannot_use_money_already_paid(self):
        self.setup_payment()
        now = timezone.now()
        payroll.sync_payroll(actor=self.admin)
        self.cash(kind='payout', teacher_id=self.teacher.pk, amount=60000, paid_at=now)
        # The same minute, or two people paying at once: the second one may carry the earlier time.
        with self.assertRaises(ValidationError):
            self.cash(kind='payout', teacher_id=self.teacher.pk, amount=60000, paid_at=now - timedelta(milliseconds=1))
        self.assertEqual(payroll.payable(self.teacher.pk, timezone.now()), 0)

    def test_cash_idempotency_reversal_and_history_guard(self):
        key, at = uuid.uuid4(), timezone.now()
        entry = self.cash(key=key, paid_at=at)
        self.assertEqual(self.cash(key=key, paid_at=at).pk, entry.pk)
        kwargs = dict(actor=self.admin, entry_id=entry.pk, paid_at=timezone.now(), reason='Pul qaytdi', key=uuid.uuid4())
        payroll.reverse_cash(**kwargs)
        payroll.reverse_cash(**kwargs)
        with self.assertRaises(ValidationError):
            payroll.reverse_cash(**{**kwargs, 'key': uuid.uuid4()})
        self.assertEqual(billing.total(CashEntry.objects.all()), 0)
        with self.assertRaises(IntegrityError), transaction.atomic():
            CashEntry.objects.filter(pk=entry.pk).update(amount=1)

    def test_teacher_all_reports_payroll_cash_and_exports_denied(self):
        self.login_as(self.teacher)
        urls = ['/reports/', '/reports/export.csv', '/reports/snapshots/', '/reports/payroll/sync/',
            '/reports/agreements/', '/reports/agreements/new/', '/reports/cash/', '/reports/cash/new/',
            '/reports/payroll/correct/', '/reports/payroll/']
        urls += [f'/reports/agreements/{uuid.uuid4()}/close/', f'/reports/cash/{uuid.uuid4()}/reverse/']
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 403, url)
            self.assertEqual(self.client.post(url, {}).status_code, 403, url)
        with self.assertRaises(PermissionDenied):
            reports.month_report(actor=self.teacher, month=self.month)
        with self.assertRaises(PermissionDenied):
            payroll.sync_payroll(actor=self.teacher)
        with self.assertRaises(PermissionDenied):
            self.cash(actor=self.teacher)

    def test_admin_views_no_store_and_csrf(self):
        self.setup_payment()
        self.login_as(self.admin)
        response = self.client.get('/reports/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response['Cache-Control'])
        self.assertContains(response, '200\u202f000')  # grouped digits, owner 2026-12-21
        self.assertEqual(self.client.get('/reports/export.csv').status_code, 200)
        client = self.login_as(self.admin, Client(enforce_csrf_checks=True))
        self.assertEqual(client.post('/reports/payroll/sync/', {}).status_code, 403)

    def test_tashkent_month_cash_boundary_and_backdated_live_report(self):
        start, _ = reports.bounds(self.month)
        self.pay(amount=100, received_at=start - timedelta(seconds=1))
        self.pay(amount=200, received_at=start)
        self.assertEqual(self.report()['summary']['collected'], 200)
        previous = (self.month - timedelta(days=1)).replace(day=1)
        self.assertEqual(reports.month_report(actor=self.admin, month=previous)['summary']['collected'], 100)
        self.assertEqual(self.report()['summary']['credit'], 300)

    def test_default_cash_form_preserves_instant_for_immediate_payout(self):
        from .forms import CashForm
        self.setup_payment()
        form = CashForm()
        exact = form.initial['paid_at_exact']
        bound = CashForm({'key': uuid.uuid4(), 'kind': 'payout', 'teacher_id': self.teacher.pk,
            'amount': 60000, 'paid_at': exact.strftime('%Y-%m-%dT%H:%M:%S'),
            'paid_at_exact': exact.isoformat(), 'category': 'Maosh', 'reason': 'Sinov'})
        self.assertTrue(bound.is_valid(), bound.errors)
        self.assertEqual(bound.cleaned_data['paid_at'], exact)


class ParallelReportingTests(ReportingMixin, TransactionTestCase):
    def setUp(self):
        self.setUpTestData()
        self.fixture()
        self.setup_payment()

    @skipUnless(connection.vendor == 'postgresql', 'Row locks exist only on PostgreSQL; one Durable Object runs one request at a time.')
    def test_report_read_does_not_wait_for_account_write_lock(self):
        from accounts.models import User
        done = Event()

        def read():
            close_old_connections()
            try:
                body = self.report()
                done.set()
                return body
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                User.objects.select_for_update().get(pk=self.admin.pk)
                future = pool.submit(read)
                completed_while_locked = done.wait(timeout=3)
            body = future.result(timeout=10)
        self.assertTrue(completed_while_locked, 'Read-only report waited for the account row lock.')
        self.assertEqual(body['summary']['collected'], 200000)

    def test_parallel_sync_and_payout_do_not_duplicate(self):
        barrier = Barrier(2)

        def run(actor_id):
            from accounts.models import User
            close_old_connections()
            try:
                actor = User.objects.get(pk=actor_id)
                barrier.wait(timeout=10)
                payroll.sync_payroll(actor=actor)
                try:
                    self.cash(actor=actor, kind='payout', teacher_id=self.teacher.pk, amount=60000)
                    return 'paid'
                except ValidationError:
                    return 'blocked'
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            result = list(pool.map(run, [self.admin.pk, self.owner.pk]))
        self.assertCountEqual(result, ['paid', 'blocked'])
        self.assertEqual(billing.total(PayrollLine.objects.all()), 60000)
        self.assertEqual(billing.total(CashEntry.objects.filter(kind='payout')), 60000)

    @skipUnless(connection.vendor == 'postgresql', 'Row locks exist only on PostgreSQL; one Durable Object runs one request at a time.')
    def test_teacher_coin_award_can_overlap_payroll_sync_without_fk_deadlock(self):
        from gamification import services as coins
        ready, teacher_locked = Event(), Event()
        original_weights, original_wallet = payroll.weights_for, coins.wallet_for

        def weights(calculation):
            ready.set()
            self.assertTrue(teacher_locked.wait(timeout=10))
            return original_weights(calculation)

        def wallet(student_id):
            teacher_locked.set()
            return original_wallet(student_id)

        def sync():
            close_old_connections()
            try:
                payroll.sync_payroll(actor=self.admin)
            finally:
                close_old_connections()

        def award():
            close_old_connections()
            try:
                self.assertTrue(ready.wait(timeout=10))
                coins.award(actor=self.teacher, group_id=self.group.pk, student_id=self.student.pk,
                    amount=5, reason='Parallel sinov', key=uuid.uuid4())
            finally:
                close_old_connections()

        with patch('reporting.payroll.weights_for', side_effect=weights), patch('gamification.services.wallet_for', side_effect=wallet):
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(sync), pool.submit(award)]
                for future in futures:
                    future.result(timeout=20)
        self.assertEqual(billing.total(PayrollLine.objects.all()), 60000)
