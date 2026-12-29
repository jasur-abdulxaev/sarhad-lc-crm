import hashlib
import hmac
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from io import BytesIO
from unittest.mock import patch
from urllib.parse import urlencode

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from PIL import Image

from academics.models import Course, Enrollment, Group, Student
from gamification import services as coins
from gamification.models import CoinEntry, CoinWallet, Reward
from gamification.tests import CoinMixin
from . import rating, services, telegram
from .models import RewardOrder, RewardPhoto, StudentAccess

TOKEN = '1:test-token'


def init_data(user_id=77, token=TOKEN, age=0):
    fields = {'auth_date': str(int(time.time()) - age), 'user': json.dumps({'id': user_id})}
    text = '\n'.join(f'{key}={fields[key]}' for key in sorted(fields))
    secret = hmac.new(b'WebAppData', token.encode(), hashlib.sha256).digest()
    return urlencode({**fields, 'hash': hmac.new(secret, text.encode(), hashlib.sha256).hexdigest()})


class PortalMixin(CoinMixin):
    def setUp(self):
        self.fixture()
        self.award()  # 100 coins; the reward costs 80

    def sign_in(self, **extra):
        student, password = services.give_access(actor=self.admin, student_id=self.student.pk)
        return self.client.post(reverse('portal:login'), {'code': student.internal_code.lower(), 'password': password, **extra})

    def order(self, **kwargs):
        return services.order_reward(**{'student_id': self.student.pk, 'reward_id': self.reward.pk, 'key': uuid.uuid4(), **kwargs})

    def leave(self, day):
        self.student.refresh_from_db()
        self.student.status = 'left'
        with patch('academics.models.timezone.localdate', return_value=day):
            self.student.save()

    def expire(self, day):
        with patch('portal.services.timezone.localdate', return_value=day):
            return services.expire_frozen_coins()


@override_settings(SECURE_SSL_REDIRECT=False)
class PortalTests(PortalMixin, TestCase):
    def test_shop_is_open_but_coins_and_orders_need_sign_in(self):
        page = self.client.get(reverse('portal:shop'))
        self.assertContains(page, self.reward.name)
        self.assertNotContains(page, self.student.full_name)
        for url in (reverse('portal:coins'), reverse('portal:order', args=[self.reward.pk])):
            self.assertRedirects(self.client.get(url), reverse('portal:login'))
        self.client.post(reverse('portal:order', args=[self.reward.pk]), {'key': uuid.uuid4()})
        self.assertFalse(RewardOrder.objects.exists())

    def test_pupil_orders_and_admin_delivers(self):
        self.assertRedirects(self.sign_in(), reverse('portal:home'))
        self.assertContains(self.client.get(reverse('portal:order', args=[self.reward.pk])), '20 coin')
        key = uuid.uuid4()
        for _ in range(2):  # a double tap spends once
            self.assertEqual(self.client.post(reverse('portal:order', args=[self.reward.pk]), {'key': key}).status_code, 302)
        self.assertEqual(self.reconcile(), 20)
        self.assertContains(self.client.get(reverse('portal:coins')), 'Kutilmoqda')
        order = RewardOrder.objects.get()
        self.login_as(self.owner)
        self.assertContains(self.client.get('/'), '1 ta sovg‘a buyurtmasi')
        self.login_as(self.admin)
        page = self.client.get('/')
        self.assertContains(page, '1 ta sovg‘a buyurtmasi')
        self.assertEqual([link['count'] for part in page.context['workspace']['navigation'] for link in part['items'] if link['label'] == 'Buyurtmalar'], [1])
        self.assertContains(self.client.get(reverse('coins:redemptions')), 'Topshirilishi kerak')
        self.client.post(reverse('portal:deliver', args=[order.pk]))
        order.refresh_from_db()
        self.assertEqual(order.delivered_by, self.admin)
        self.assertNotContains(self.client.get(reverse('coins:redemptions')), 'Topshirilishi kerak')
        self.assertNotContains(self.client.get('/'), 'sovg‘a buyurtmasi')

    def test_cancel_returns_coins_and_blocks_delivery(self):
        order = self.order()
        coins.cancel_redemption(actor=self.admin, redemption_id=order.pk, reason='Tugagan', key=uuid.uuid4())
        self.assertEqual(self.reconcile(), 100)
        self.assertFalse(services.pending_orders().exists())
        with self.assertRaises(ValidationError):
            services.deliver(actor=self.admin, order_id=order.pk)

    def test_not_enough_coins_or_hidden_gift(self):
        self.order()
        with self.assertRaisesMessage(ValidationError, 'endi yo‘q'):
            self.order(reward_id=Reward.objects.create(name='Arxiv', coin_price=5, is_active=False).pk)
        costly = Reward.objects.create(name='Qimmat', coin_price=50)
        with self.assertRaisesMessage(ValidationError, 'yana 30 coin'):
            self.order(reward_id=costly.pk)
        self.assertEqual(self.reconcile(), 20)

    def test_student_sign_in_opens_nothing_in_the_crm(self):
        self.sign_in()
        for url in ('/', '/coins/', '/center/students/', '/billing/', '/reports/', '/staff/'):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn('/login/', response.url)
        self.assertNotEqual(self.client.post(reverse('portal:access', args=[self.student.pk])).status_code, 200)

    def test_only_management_gives_access(self):
        with self.assertRaises(PermissionDenied):
            services.give_access(actor=self.teacher, student_id=self.student.pk)
        self.login_as(self.teacher)
        self.assertEqual(self.client.post(reverse('portal:access', args=[self.student.pk])).status_code, 403)
        self.login_as(self.admin)
        page = self.client.post(reverse('portal:access', args=[self.student.pk]))
        self.assertContains(page, self.student.internal_code)
        self.assertNotIn(StudentAccess.objects.get().password, page.content.decode())
        self.assertEqual(self.client.get(reverse('academics:detail', args=['students', self.student.pk])).status_code, 200)

    def test_new_password_ends_old_sign_in(self):
        self.sign_in()
        self.assertEqual(self.client.get(reverse('portal:coins')).status_code, 200)
        services.give_access(actor=self.admin, student_id=self.student.pk)
        self.assertEqual(self.client.get(reverse('portal:coins')).status_code, 302)

    def test_wrong_passwords_are_throttled_without_touching_staff(self):
        services.give_access(actor=self.admin, student_id=self.student.pk)
        data = {'code': self.student.internal_code, 'password': 'xato'}
        for _ in range(5):
            self.assertContains(self.client.post(reverse('portal:login'), data), 'Login yoki parol')
        self.assertEqual(self.client.post(reverse('portal:login'), data).status_code, 429)
        self.assertNotEqual(self.client.post('/login/', {'username': 'x', 'password': 'y'}).status_code, 429)

    def test_frozen_for_a_month_then_expired(self):
        self.leave(date(2027, 1, 31))
        self.assertEqual(services.freeze_ends(self.student), date(2027, 2, 28))
        with self.assertRaisesMessage(ValidationError, 'muzlatilgan'):
            self.order()
        with self.assertRaisesMessage(ValidationError, 'muzlatilgan'):
            self.redeem()
        self.assertEqual(self.expire(date(2027, 2, 27)), 0)
        self.assertEqual(self.expire(date(2027, 2, 28)), 1)
        self.assertEqual(self.expire(date(2027, 3, 1)), 0)
        self.assertEqual(self.reconcile(), 0)
        self.assertEqual(CoinEntry.objects.filter(kind='earn').count(), 1)  # history stays
        self.login_as(self.admin)
        self.assertContains(self.client.get(reverse('coins:history')), '-100')

    def test_return_within_a_month_keeps_coins(self):
        self.leave(date(2027, 1, 10))
        self.student.status = 'active'
        self.student.save()
        self.assertIsNone(self.student.left_on)
        self.assertEqual(self.expire(date(2027, 6, 1)), 0)
        self.assertEqual(self.order().redemption.unit_price, 80)

    def test_older_left_pupils_get_a_full_month(self):
        Student.objects.filter(pk=self.student.pk).update(status='left')
        self.assertEqual(self.expire(date(2027, 1, 5)), 0)
        self.assertEqual(self.expire(date(2027, 2, 5)), 1)

    def test_reward_photo(self):
        data = BytesIO()
        Image.new('RGB', (900, 600), 'red').save(data, 'PNG')
        self.login_as(self.admin)
        response = self.client.post(reverse('coins:reward-new'), {'key': uuid.uuid4(), 'name': 'Koptok', 'coin_price': 10,
            'is_active': 'on', 'reason': 'Yangi', 'photo': SimpleUploadedFile('k.png', data.getvalue(), 'image/png')})
        self.assertEqual(response.status_code, 302)
        photo = RewardPhoto.objects.get()
        ready = self.client.post(reverse('coins:reward-new'), {'key': uuid.uuid4(), 'name': 'Termos', 'coin_price': 10,
            'is_active': 'on', 'reason': 'Yangi', 'ready_photo': 'termos'})
        self.assertEqual(ready.status_code, 302)
        self.assertEqual(RewardPhoto.objects.count(), 2)
        self.client.logout()
        response = self.client.get(reverse('portal:photo', args=[photo.pk]))
        self.assertEqual(Image.open(BytesIO(response.content)).size, (480, 480))
        self.assertNotIn('immutable', response['Cache-Control'])
        page = self.client.get(reverse('portal:shop')).content.decode()
        address = next(part for part in page.split('"') if part.startswith(response.request['PATH_INFO'] + '?v='))
        self.assertIn('immutable', self.client.get(address)['Cache-Control'])  # the phone keeps this photo


@override_settings(SECURE_SSL_REDIRECT=False)
class RatingTests(PortalMixin, TestCase):
    def pupil(self, code, name, group, amount=0):
        student = Student.objects.create(internal_code=code, full_name=name)
        Enrollment.objects.create(group=group, student=student, join_date=group.start_date)
        if amount:
            self.coins(student, group, amount)
        return student

    def coins(self, student, group, amount):
        return coins.award(actor=self.admin, group_id=group.pk, student_id=student.pk, amount=amount,
            reason='Darsda faol', key=uuid.uuid4())

    def new_group(self, name, course):
        return Group.objects.create(name=name, course=course, capacity=9, start_date=self.group.start_date, status='active')

    def names(self, by, scope):
        return [(row['rank'], row['name'], row['score']) for row in rating.rating(self.student, by, scope.pk)['rows']]

    def test_course_rating_never_mixes_subjects(self):
        english = self.group.course
        history = self.new_group('Tarix 7', Course.objects.create(name='Tarix', monthly_price=1))
        self.pupil('R1', 'Karimov Aziz', self.new_group('English B', english), 60)
        self.pupil('R2', 'Tarixchi Bola', history, 90)
        # The same pupil also studies history: those coins stay in the history rating.
        Enrollment.objects.create(group=history, student=self.student, join_date=history.start_date)
        self.coins(self.student, history, 40)
        english_rows = self.names('course', english)
        self.assertEqual(english_rows[:2], [(1, 'Own student', 100), (2, 'Karimov A.', 60)])
        self.assertNotIn('Tarixchi B.', [row[1] for row in english_rows])
        self.assertEqual(self.names('course', history.course), [(1, 'Tarixchi B.', 90), (2, 'Own student', 40)])
        self.assertNotIn('Karimov Aziz', [row[1] for row in self.names('group', self.group)])
        self.assertEqual(rating.scopes(self.student, 'course'), [(english.pk, english.name), (history.course_id, 'Tarix')])

    def test_only_current_pupils_and_this_months_kept_coins_count(self):
        group = self.new_group('English C', self.group.course)
        Enrollment.objects.create(group=group, student=self.student, join_date=group.start_date)
        gone = self.pupil('R3', 'Ketgan Bola', group, 70)
        gone.status = 'left'
        gone.save()
        cancelled = self.coins(self.pupil('R4', 'Bekor Bola', group), group, 50)
        coins.reverse_award(actor=self.admin, entry_id=cancelled.pk, reason='Xato berilgan', key=uuid.uuid4())
        self.assertEqual({row[1:] for row in self.names('group', group)}, {('Bekor Bola', 0), ('Own student', 0)})
        self.order()  # spending coins does not lower the place
        self.assertEqual(self.names('group', self.group)[0], (1, 'Own student', 100))
        with patch('portal.rating.tashkent_today', return_value=date(2099, 1, 5)):
            self.assertEqual(rating.rating(self.student, 'group', self.group.pk)['mine']['score'], 0)

    def test_ties_share_a_place_and_own_row_shows_below_the_top(self):
        group = self.new_group('English D', self.group.course)
        Group.objects.filter(pk=group.pk).update(capacity=30)
        for number in range(rating.TOP + 1):
            self.coins(self.pupil(f'T{number}', f'Bola {number:02}', group, 100), group, 10)
        data = rating.rating(self.student, 'course', self.group.course_id)
        self.assertEqual({row['rank'] for row in data['rows']}, {1})
        self.assertEqual((len(data['rows']), data['mine']['rank'], data['outside']), (rating.TOP, rating.TOP + 2, True))

    def test_page_needs_sign_in_and_opens_only_own_scopes(self):
        url = reverse('portal:rating')
        self.assertRedirects(self.client.get(url), reverse('portal:login'))
        self.sign_in()
        for query in ({}, {'by': 'group', 'id': self.foreign_group.pk}, {'by': 'group', 'id': 'x'},
                      {'by': 'course'}, {'by': 'course', 'id': uuid.uuid4()}):
            page = self.client.get(url, query)
            self.assertContains(page, 'Own student')
            self.assertNotContains(page, self.foreign.full_name)


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN)
class TelegramTests(PortalMixin, TestCase):
    def test_init_data_signature(self):
        self.assertEqual(telegram.verified_user_id(init_data()), 77)
        self.assertIsNone(telegram.verified_user_id(init_data(token='2:other')))
        self.assertIsNone(telegram.verified_user_id(init_data(age=90000)))
        self.assertIsNone(telegram.verified_user_id('hash=ў&user=1'))

    def test_messages_go_to_the_signed_in_phone_until_sign_out(self):
        self.sign_in(init_data=init_data())
        self.assertEqual(StudentAccess.objects.get().telegram_id, 77)
        with patch('portal.telegram.send') as send, self.captureOnCommitCallbacks(execute=True):
            self.award(amount=5)
        self.assertEqual(send.call_args.args[0], 77)
        self.assertIn('+5 coin', send.call_args.args[1])
        with patch('portal.telegram.send') as send, self.captureOnCommitCallbacks(execute=True):
            services.deliver(actor=self.admin, order_id=self.order().pk)
        self.assertIn(self.reward.name, send.call_args.args[1])
        self.client.post(reverse('portal:logout'))
        with patch('portal.telegram.send') as send, self.captureOnCommitCallbacks(execute=True):
            self.award(amount=5)
        send.assert_not_called()

    def test_webhook_needs_the_secret(self):
        body = json.dumps({'message': {'chat': {'id': 5, 'type': 'private'}, 'text': '/start'}})
        url = reverse('telegram-webhook')
        self.assertEqual(self.client.post(url, body, content_type='application/json').status_code, 404)
        reply = self.client.post(url, body, content_type='application/json',
            headers={'X-Telegram-Bot-Api-Secret-Token': telegram.webhook_secret()}).json()
        self.assertEqual(reply['chat_id'], 5)
        self.assertTrue(reply['reply_markup']['inline_keyboard'][0][0]['web_app']['url'].endswith('/app/'))


class OrderRaceTests(PortalMixin, TransactionTestCase):
    def setUp(self):
        type(self).setUpTestData()
        super().setUp()

    def test_parallel_orders_spend_once(self):
        def attempt(_):
            close_old_connections()
            try:
                self.order()
                return True
            except ValidationError:
                return False
            finally:
                close_old_connections()
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(attempt, range(2))), [False, True])
        self.assertEqual(self.reconcile(), 20)
        self.assertEqual(CoinWallet.objects.get(pk=self.student.pk).balance, 20)
