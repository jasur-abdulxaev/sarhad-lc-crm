import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, transaction
from django.db.models import Sum
from django.http import Http404
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from academics.models import AuditEvent, Enrollment
from academics.services import Conflict
from academics.tests import DataMixin
from . import selectors, services
from .models import CoinCategory, CoinEntry, CoinRequest, CoinWallet, Redemption, Reward


class CoinMixin(DataMixin):
    def fixture(self):
        self.reward = Reward.objects.create(name='Sinov daftar', coin_price=80, stock=1)
        self.category = CoinCategory.objects.create(name='Uy vazifa', suggested_amount=5)

    def award(self, **kwargs):
        return services.award(**{'actor': self.teacher, 'group_id': self.group.pk, 'student_id': self.student.pk,
            'amount': 100, 'reason': 'Sinov yutuq', 'key': uuid.uuid4(), 'category_id': self.category.pk, **kwargs})

    def deduct(self, **kwargs):
        return services.deduct(**{'actor': self.teacher, 'group_id': self.group.pk, 'student_id': self.student.pk,
            'amount': 5, 'reason': 'Sinov ayirish', 'key': uuid.uuid4(), **kwargs})

    def redeem(self, **kwargs):
        return services.redeem(**{'actor': self.admin, 'student_id': self.student.pk, 'reward_id': self.reward.pk,
            'quantity': 1, 'reason': 'Daftar topshirildi', 'key': uuid.uuid4(), **kwargs})

    def reconcile(self, student=None):
        wallet = CoinWallet.objects.get(student=student or self.student)
        self.assertEqual(wallet.balance, wallet.entries.aggregate(value=Sum('amount'))['value'] or 0)
        return wallet.balance


@override_settings(SECURE_SSL_REDIRECT=False)
class CoinTests(CoinMixin, TestCase):
    def setUp(self):
        self.fixture()

    def test_no_lesson_sunday_night_award_and_edit_history(self):
        sunday = self.today + timedelta(days=(6 - self.today.weekday()) % 7)
        night = datetime.combine(sunday, time(23, 30), ZoneInfo('Asia/Tashkent'))
        with patch('django.utils.timezone.now', return_value=night):
            self.award()
        self.assertEqual(self.reconcile(), 100)
        self.category.name = 'O‘zgargan sabab'
        self.category.save()
        self.assertEqual(CoinEntry.objects.get().category_name, 'Uy vazifa')
        self.assertEqual(CoinEntry.objects.get().actor_id, self.teacher.pk)
        self.assertEqual(AuditEvent.objects.filter(action='coin.award').count(), 1)

    def test_request_rate_is_not_daily_amount_limit(self):
        key = uuid.uuid4()
        first = self.award(key=key)
        for _ in range(59):
            self.award(amount=services.MAX_AWARD)
        self.assertEqual(self.award(key=key).pk, first.pk)
        with self.assertRaises(ValidationError):
            self.award()
        self.assertEqual(self.reconcile(), 6000)

    def test_expired_future_foreign_inactive_teacher_student(self):
        for teacher in [self.other]:
            with self.assertRaises(Http404):
                self.award(actor=teacher)
        self.group.assignments.update(end_date=self.today - timedelta(days=1))
        with self.assertRaises(Http404):
            self.award()
        self.group.assignments.update(end_date=None, start_date=self.today + timedelta(days=1))
        with self.assertRaises(Http404):
            self.award()
        self.group.assignments.update(start_date=self.start)
        self.student.status = 'paused'
        self.student.save()
        with self.assertRaises(Http404):
            self.award()
        self.teacher.is_active = False
        self.teacher.save()
        with self.assertRaises(PermissionDenied):
            self.award()

    def test_assignment_expiring_while_waiting_for_wallet_lock(self):
        self.group.assignments.update(end_date=self.today)
        with patch('gamification.services.tashkent_today', side_effect=[self.today, self.today + timedelta(days=1)]):
            with self.assertRaises(Http404):
                self.award()
        self.assertEqual(CoinEntry.objects.count(), 0)

    def test_invalid_amount_reason_and_category(self):
        for data in [{'amount': 0}, {'amount': -1}, {'amount': 1.5}, {'amount': True},
                     {'reason': 'x' * 301}, {'amount': services.MAX_AWARD + 1},
                     {'amount': services.MAX_COIN + 1}]:
            with self.assertRaises(ValidationError):
                self.award(**data)
        self.category.is_active = False
        self.category.save()
        with self.assertRaises(ValidationError):
            self.award()
        self.assertEqual(CoinEntry.objects.count(), 0)

    def test_idempotency_mismatch(self):
        key = uuid.uuid4()
        entry = self.award(key=key)
        self.assertEqual(self.award(key=key).pk, entry.pk)
        with self.assertRaises(Conflict):
            self.award(key=key, amount=99)
        self.assertEqual(self.reconcile(), 100)

    def test_teacher_deduction_scope_balance_audit_and_admin_reversal(self):
        original = self.award()
        self.login_as(self.teacher)
        url = reverse('coins:deduct', args=[self.group.pk, self.student.pk])
        form = self.client.get(url)
        self.assertContains(form, 'Hamyonda 100 coin bor.')
        # The journal adds and deducts in one box now (owner 2026-12-19); this page stays for direct links.
        self.assertNotContains(self.client.get(reverse('academics:teaching-group', args=[self.group.pk])), url)
        data = {'amount': 5, 'key': str(uuid.uuid4()), 'reason': 'Sinov ayirish'}
        for invalid in [{**data, 'amount': 101}, {**data, 'reason': ' '}]:
            self.assertEqual(self.client.post(url, invalid).status_code, 400)
        foreign_student = reverse('coins:deduct', args=[self.group.pk, self.foreign.pk])
        foreign_group = reverse('coins:deduct', args=[self.foreign_group.pk, self.foreign.pk])
        for forbidden in [foreign_student, foreign_group]:
            self.assertEqual(self.client.get(forbidden).status_code, 404)
            self.assertEqual(self.client.post(forbidden, data).status_code, 404)
        with self.assertRaises(Http404):
            self.deduct(actor=self.other)
        for _ in range(2):
            self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(self.client.post(url, {**data, 'amount': 6}).status_code, 409)
        entry = CoinEntry.objects.get(kind=CoinEntry.Kind.DEDUCTION)
        self.assertEqual((entry.amount, entry.actor_id, entry.group_id), (-5, self.teacher.pk, self.group.pk))
        self.assertEqual(self.reconcile(), 95)
        audit = AuditEvent.objects.get(action='coin.deduct', entity_id=entry.pk)
        self.assertEqual(audit.changes, {'amount': -5, 'before': 100, 'after': 95})
        self.assertContains(self.client.get(reverse('coins:history')), 'Sinov ayirish')
        reversal = reverse('coins:reverse', args=[entry.pk])
        self.assertEqual(self.client.post(reversal, data).status_code, 403)
        self.login_as(self.admin)
        self.assertEqual(self.client.post(reversal, {'key': uuid.uuid4(), 'reason': 'Sinov qaytarish'}).status_code, 302)
        self.assertEqual(self.reconcile(), 100)
        self.assertEqual(CoinEntry.objects.get(pk=original.pk).amount, 100)
        self.login_as(self.teacher)
        self.assertContains(self.client.get(reverse('coins:history')), 'Ayirish administrator tomonidan qaytarildi.')

    def test_redeem_stock_price_snapshot_and_cancel_once(self):
        self.award()
        key = uuid.uuid4()
        redemption = self.redeem(key=key)
        self.assertEqual(self.redeem(key=key).pk, redemption.pk)
        self.reward.refresh_from_db()
        self.assertEqual((self.reconcile(), self.reward.stock), (20, 0))
        self.reward.coin_price = 300
        self.reward.save()
        kwargs = dict(actor=self.admin, redemption_id=redemption.pk, reason='Sovg‘a qaytdi', key=uuid.uuid4())
        services.cancel_redemption(**kwargs)
        services.cancel_redemption(**kwargs)
        with self.assertRaises(ValidationError):
            services.cancel_redemption(**{**kwargs, 'key': uuid.uuid4()})
        self.reward.refresh_from_db()
        self.assertEqual((self.reconcile(), self.reward.stock), (100, 1))
        self.assertEqual(redemption.unit_price, 80)

    def test_http_coin_cycle_retries_preserve_wallet_ranking_and_stock(self):
        self.login_as(self.teacher)
        group_url = reverse('coins:group', args=[self.group.pk])
        award = {'student_id': str(self.student.pk), 'amount': 100, 'key': str(uuid.uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.post(group_url, award).status_code, 302)
        self.assertEqual(self.client.post(group_url, {**award, 'amount': 99}).status_code, 409)
        deduction_url = reverse('coins:deduct', args=[self.group.pk, self.student.pk])
        deduction = {'amount': 5, 'reason': 'Qabul sinovi', 'key': str(uuid.uuid4())}
        for invalid in ({**deduction, 'reason': ' '}, {**deduction, 'amount': 101}):
            self.assertEqual(self.client.post(deduction_url, invalid).status_code, 400)
        for _ in range(2):
            self.assertEqual(self.client.post(deduction_url, deduction).status_code, 302)
        self.assertEqual(self.reconcile(), 95)
        self.assertEqual(CoinEntry.objects.count(), 2)
        self.login_as(self.admin)
        redeem_url = reverse('coins:redeem')
        redemption_data = {'student_id': str(self.student.pk), 'reward_id': str(self.reward.pk),
                           'quantity': 1, 'reason': 'Sovg‘a topshirildi', 'key': str(uuid.uuid4())}
        for _ in range(2):
            self.assertEqual(self.client.post(redeem_url, redemption_data).status_code, 302)
        redemption = Redemption.objects.get()
        self.reward.refresh_from_db()
        self.assertEqual((self.reconcile(), self.reward.stock), (15, 0))
        cancel_url = reverse('coins:cancel', args=[redemption.pk])
        cancellation = {'reason': 'Sovg‘a qaytarildi', 'key': str(uuid.uuid4())}
        self.login_as(self.teacher)
        self.assertEqual(self.client.post(cancel_url, cancellation).status_code, 403)
        response = self.client.get(group_url)
        self.assertEqual(response.context['ranking'][0]['score'], 100)
        self.assertEqual(response.context['students'][0]['coin_balance'], 15)
        self.login_as(self.admin)
        for _ in range(2):
            self.assertEqual(self.client.post(cancel_url, cancellation).status_code, 302)
        self.assertEqual(self.client.post(cancel_url, {**cancellation, 'key': str(uuid.uuid4())}).status_code, 400)
        self.reward.refresh_from_db()
        self.assertEqual((self.reconcile(), self.reward.stock), (95, 1))
        self.assertEqual(CoinEntry.objects.count(), 4)
        self.assertEqual(CoinRequest.objects.count(), 4)
        self.assertEqual(AuditEvent.objects.filter(action__in=[
            'coin.award', 'coin.deduct', 'coin.redeem', 'coin.cancel']).count(), 4)
        self.login_as(self.teacher)
        response = self.client.get(group_url)
        self.assertEqual(response.context['ranking'][0]['score'], 100)
        self.assertEqual(response.context['students'][0]['coin_balance'], 95)

    def test_spent_award_reversal_debt_is_private_next_award_allowed(self):
        entry = self.award(amount=80)
        self.redeem()
        services.reverse_award(actor=self.admin, entry_id=entry.pk, reason='Xato award', key=uuid.uuid4())
        self.assertEqual(self.reconcile(), -80)
        self.assertEqual(list(selectors.student_rows(self.teacher, self.group.pk))[0]['coin_balance'], 0)
        self.assertEqual(list(selectors.student_rows(self.admin, self.group.pk))[0]['coin_balance'], -80)
        with self.assertRaises(ValidationError):
            self.redeem()
        self.award(amount=5)
        self.assertEqual(self.reconcile(), -75)

    def test_reverse_award_idempotent_and_twice_blocked(self):
        entry = self.award()
        kwargs = dict(actor=self.admin, entry_id=entry.pk, reason='Xato', key=uuid.uuid4())
        services.reverse_award(**kwargs)
        services.reverse_award(**kwargs)
        with self.assertRaises(ValidationError):
            services.reverse_award(**{**kwargs, 'key': uuid.uuid4()})
        self.assertEqual(self.reconcile(), 0)

    def test_shop_no_balance_stock_and_technical_rate(self):
        with self.assertRaises(ValidationError):
            self.redeem()
        self.award()
        self.redeem()
        with self.assertRaises(ValidationError):
            self.redeem()
        # D36: a single award is capped at 100 coins; repeated awards remain allowed.
        with self.assertRaises(ValidationError):
            self.award(amount=services.MAX_AWARD + 1)
        self.award(amount=services.MAX_AWARD)
        self.award(amount=services.MAX_AWARD)
        self.assertEqual(self.reconcile(), 220)

    def test_monthly_group_ranking_reversal_redeem_adjustment_ties(self):
        entry = self.award(amount=100)
        self.redeem()
        services.adjust(actor=self.admin, student_id=self.student.pk, amount=50, reason='Tuzatish', key=uuid.uuid4())
        self.assertEqual(selectors.leaderboard(self.teacher, self.group.pk)[0]['score'], 100)
        services.reverse_award(actor=self.admin, entry_id=entry.pk, reason='Xato', key=uuid.uuid4())
        self.assertEqual(selectors.leaderboard(self.teacher, self.group.pk)[0]['score'], 0)
        Enrollment.objects.create(group=self.group, student=self.foreign, join_date=self.start)
        self.award(amount=10)
        self.award(student_id=self.foreign.pk, amount=10)
        self.assertEqual([row['rank'] for row in selectors.leaderboard(self.teacher, self.group.pk)], [1, 1])

    def test_tashkent_month_boundary(self):
        first = (self.today.replace(day=28) + timedelta(days=4)).replace(day=1)
        before = datetime.combine(first, datetime.min.time(), dt_timezone.utc) - timedelta(hours=5, seconds=1)
        with patch('django.utils.timezone.now', return_value=before):
            self.award()
        with patch('django.utils.timezone.now', return_value=before + timedelta(seconds=1)):
            self.assertEqual(selectors.leaderboard(self.teacher, self.group.pk), [])

    def test_catalog_version_and_teacher_management_denial(self):
        data = dict(name=self.reward.name, coin_price=90, stock=2, is_active=True)
        services.save_catalog(actor=self.admin, model=Reward, data=data, pk=self.reward.pk,
            expected_version=1, key=uuid.uuid4(), reason='Qoldiq')
        with self.assertRaises(Conflict):
            services.save_catalog(actor=self.admin, model=Reward, data=data, pk=self.reward.pk,
                expected_version=1, key=uuid.uuid4(), reason='Qoldiq')
        with self.assertRaises(PermissionDenied):
            self.redeem(actor=self.teacher)
        with self.assertRaises(PermissionDenied):
            services.adjust(actor=self.teacher, student_id=self.student.pk, amount=10, reason='Xato', key=uuid.uuid4())

    def test_atomic_audit_and_db_append_only(self):
        with patch('gamification.services.AuditEvent.objects.create', side_effect=RuntimeError('audit unavailable')):
            with self.assertRaises(RuntimeError):
                self.award()
        self.assertEqual(CoinWallet.objects.count(), 0)
        self.assertEqual(CoinRequest.objects.count(), 0)
        entry = self.award()
        with self.assertRaises(IntegrityError), transaction.atomic():
            CoinEntry.objects.filter(pk=entry.pk).update(amount=1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            CoinEntry.objects.filter(pk=entry.pk).delete()
        self.assertEqual(self.reconcile(), 100)

    def test_teacher_projection_history_scope_and_csrf(self):
        entry = self.award()
        self.login_as(self.teacher)
        response = self.client.get(f'/coins/groups/{self.group.pk}/')
        self.assertEqual(response.status_code, 200)
        for private in ['PRIVATE-PHONE', 'PRIVATE-PARENT', 'PRIVATE-NOTES', '647301', '681301']:
            self.assertNotContains(response, private)
        self.assertEqual(self.client.get(f'/coins/groups/{self.foreign_group.pk}/').status_code, 404)
        for url in ['/coins/redeem/', '/coins/redemptions/', '/coins/rewards/new/', '/coins/categories/new/',
                    f'/coins/entries/{entry.pk}/reverse/', f'/coins/students/{self.student.pk}/adjust/']:
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, {}).status_code, 403)
        self.award(actor=self.other, group_id=self.foreign_group.pk, student_id=self.foreign.pk, reason='OTHER-PRIVATE')
        self.assertNotContains(self.client.get('/coins/history/'), 'OTHER-PRIVATE')
        self.assertContains(self.client.get('/coins/history/'), entry.reason)
        # D36: once the teacher leaves the group, its coin history is no longer visible to them.
        self.group.assignments.update(end_date=self.today - timedelta(days=1))
        self.assertNotIn(entry.pk, list(selectors.entries_for(self.teacher).values_list('pk', flat=True)))
        client = self.login_as(self.teacher, Client(enforce_csrf_checks=True))
        self.assertEqual(client.post(f'/coins/groups/{self.group.pk}/', {}).status_code, 403)


class ParallelCoinTests(CoinMixin, TransactionTestCase):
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
            except ValidationError:
                return 'blocked'
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=len(actors)) as pool:
            return list(pool.map(run, [actor.pk for actor in actors]))

    def test_same_wallet_two_redemptions_only_one(self):
        self.award()
        self.reward.stock = 2
        self.reward.save()
        results = self.parallel(lambda actor: self.redeem(actor=actor).pk, [self.admin, self.owner])
        self.assertEqual(results.count('blocked'), 1)
        self.assertEqual(self.reconcile(), 20)

    def test_last_stock_two_students(self):
        self.award()
        services.adjust(actor=self.admin, student_id=self.foreign.pk, amount=100, reason='Sinov', key=uuid.uuid4())
        results = self.parallel(lambda actor: self.redeem(actor=actor,
            student_id=self.student.pk if actor.pk == self.admin.pk else self.foreign.pk).pk, [self.admin, self.owner])
        self.assertEqual(results.count('blocked'), 1)
        self.assertEqual(Redemption.objects.count(), 1)
        self.reward.refresh_from_db()
        self.assertEqual(self.reward.stock, 0)

    def test_parallel_duplicate_award(self):
        key = uuid.uuid4()
        results = self.parallel(lambda actor: self.award(actor=actor, key=key).pk, [self.teacher, self.teacher])
        self.assertEqual(results[0], results[1])
        self.assertEqual(self.reconcile(), 100)

    def test_parallel_deductions_cannot_overdraw_wallet(self):
        self.award()
        results = self.parallel(lambda actor: self.deduct(actor=actor, amount=70).pk, [self.teacher, self.teacher])
        self.assertEqual(results.count('blocked'), 1)
        self.assertEqual(self.reconcile(), 30)

    def test_parallel_cancel_returns_stock_once(self):
        self.award()
        redemption = self.redeem()
        results = self.parallel(lambda actor: services.cancel_redemption(actor=actor,
            redemption_id=redemption.pk, reason='Qaytdi', key=uuid.uuid4()).pk, [self.admin, self.owner])
        self.assertEqual(results.count('blocked'), 1)
        self.assertEqual(self.reconcile(), 100)
        self.reward.refresh_from_db()
        self.assertEqual(self.reward.stock, 1)
