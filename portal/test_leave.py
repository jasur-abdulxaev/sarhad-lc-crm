"""Reminders at everybody's own hour and account deletion after the number is confirmed (D62)."""
import json
from datetime import datetime, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import reminders, telegram
from .models import Invite, Player, Round, TrialRequest
from .test_play import ANSWERS
from .tests import TOKEN, PortalMixin

PHONE = '+998 90 123 45 67'


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN)
class ReminderTests(PortalMixin, TestCase):
    def guest(self, chat, hours=(), **extra):
        """hours[0] was played yesterday, hours[1] the day before and so on; None is a day without playing."""
        player = Player.objects.create(name='Imrona', telegram_id=chat, **extra)
        for back, hour in enumerate(hours, 1):
            if hour is not None:
                self.play(player, self.today - timedelta(days=back), hour)
        return player

    def play(self, player, day, hour):
        row = Round.objects.create(player=player, course=self.course, kind='practice', day=day, xp=20, finished_at=timezone.now())
        moment = timezone.make_aware(datetime(day.year, day.month, day.day, hour, 30))
        Round.objects.filter(pk=row.pk).update(created_at=moment)

    def hours_of(self, chat):
        return [hour for hour in range(24) if chat in [to for to, _ in reminders.due(hour)]]

    def test_everybody_has_one_hour_of_their_own(self):
        self.guest(1)
        self.guest(2, [16, 16, 20])
        self.guest(3, [23, 23])
        self.guest(4, [6, 6])
        self.guest(5, [14])  # one day is not a habit
        self.assertEqual([self.hours_of(chat) for chat in range(1, 6)], [[19], [16], [21], [9], [19]])

    def test_many_rounds_in_one_evening_are_one_visit(self):
        player = self.guest(1, [15, 15, None, 20])
        for _ in range(5):
            self.play(player, self.today - timedelta(days=4), 20)
        self.assertEqual(self.hours_of(1), [15])

    def test_todays_unfinished_play_does_not_move_the_hour(self):
        player = self.guest(1, [16, 16])
        for _ in range(4):
            self.play(player, self.today, 10)
        Round.objects.filter(day=self.today).update(finished_at=None)
        self.assertEqual(self.hours_of(1), [16])
        Round.objects.filter(day=self.today).update(finished_at=timezone.now())
        self.assertEqual(self.hours_of(1), [])

    def test_words_change_every_day(self):
        player = self.guest(1)
        for days in (0, 3):
            texts = [reminders.text_for(player.pk, days, self.today + timedelta(days=number)) for number in range(40)]
            self.assertTrue(all(first != second for first, second in zip(texts, texts[1:])))
            self.assertEqual(len(set(texts)), len(reminders.STREAK if days else reminders.PLAIN))
            self.assertFalse([text for text in texts if '{' in text])
        self.assertFalse(set(reminders.STREAK) & set(reminders.PLAIN))


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN)
class LeaveTests(PortalMixin, TestCase):
    url = '/app/profile/delete/'

    def setUp(self):
        super().setUp()
        self.client.cookies.clear()
        self.client.post(reverse('portal:join'), ANSWERS)
        self.guest = Player.objects.get(student__isnull=True)

    def bot(self, **message):
        body = json.dumps({'message': {'chat': {'id': 5, 'type': 'private'}, **{'from': {'id': 5}, **message}}})
        return self.client.post(reverse('telegram-webhook'), body, content_type='application/json',
            headers={'X-Telegram-Bot-Api-Secret-Token': telegram.webhook_secret()}).json()

    def share(self, number='998901234567', sender=5):
        return self.bot(contact={'phone_number': number, 'user_id': sender}, **{'from': {'id': sender}})['text']

    def verified(self):
        self.guest.refresh_from_db()
        return self.guest.phone_verified_at is not None

    def test_only_the_owner_of_the_number_confirms_it(self):
        page = self.client.get(reverse('portal:profile'))
        self.assertContains(page, reverse('portal:verify'))
        self.assertNotContains(page, 'Tasdiqlangan')
        self.assertContains(self.client.get(reverse('portal:verify')), '/tasdiqlash')
        self.assertTrue(self.bot(text='/tasdiqlash')['reply_markup']['keyboard'][0][0]['request_contact'])
        self.bot(contact={'phone_number': '998901234567', 'user_id': 6})  # somebody else's contact, forwarded
        self.bot(contact={'phone_number': '998901234567'})
        self.assertIn('topilmadi', self.share('+998901112233'))
        self.assertFalse(self.verified())
        self.assertIn('tasdiqlandi', self.share('+998901234567'))
        self.assertTrue(self.verified())
        self.assertContains(self.client.get(reverse('portal:profile')), 'Tasdiqlangan')
        self.assertRedirects(self.client.get(reverse('portal:verify')), reverse('portal:profile'))

    def test_a_telegram_guest_confirms_only_their_own_account(self):
        Player.objects.filter(pk=self.guest.pk).update(telegram_id=5)
        other = Player.objects.create(name='Islom', phone=PHONE, telegram_id=8, age=5)
        self.assertIn('topilmadi', self.share('998907654321'))  # a child of 13-15 keeps the parent's number
        self.share()
        other.refresh_from_db()
        self.assertEqual((self.verified(), other.phone_verified_at), (True, None))
        self.share('998907654321', sender=8)
        other.refresh_from_db()
        self.assertEqual((other.phone, other.phone_verified_at is None), ('+998 90 765 43 21', False))

    def test_delete_needs_a_confirmed_number_and_two_answers(self):
        self.assertRedirects(self.client.post(self.url, {'answer': 'really'}), '/app/profile/verify/?delete=1')
        self.share()
        self.assertContains(self.client.get(self.url), 'value="yes"')
        self.assertContains(self.client.post(self.url, {'answer': 'yes'}), 'value="really"')
        self.assertTrue(Player.objects.filter(pk=self.guest.pk).exists())
        self.client.post(self.url, {'answer': 'really'})
        self.assertFalse(Player.objects.filter(pk=self.guest.pk).exists())

    def test_everything_is_deleted(self):
        Round.objects.create(player=self.guest, course=self.course, kind='practice', day=self.today, xp=20)
        TrialRequest.objects.create(player=self.guest, course=self.course)
        Invite.objects.create(friend=self.guest, inviter=self.student, amount=100)
        other = Player.objects.create(name='Islom', phone='+998 90 000 00 01')
        Round.objects.create(player=other, course=self.course, kind='practice', day=self.today, xp=20)
        self.share()
        self.assertContains(self.client.post(self.url, {'answer': 'really'}), 'o‘chirildi')
        self.assertEqual(list(Player.objects.values_list('name', flat=True)), ['Islom'])
        self.assertEqual((Round.objects.count(), TrialRequest.objects.count(), Invite.objects.count()), (1, 0, 0))
        self.assertRedirects(self.client.get(reverse('portal:practice')), reverse('portal:join'))

    def test_paid_invite_stays_without_the_person(self):
        Invite.objects.create(friend=self.guest, inviter=self.student, amount=100, paid_at=timezone.now(), paid_by=self.admin)
        self.share()
        self.client.post(self.url, {'answer': 'really'})
        self.guest.refresh_from_db()
        self.assertEqual((self.guest.name, self.guest.phone, self.guest.telegram_id, Invite.objects.count()), ('O‘chirilgan', '', None, 1))
        self.assertRedirects(self.client.get(reverse('portal:practice')), reverse('portal:join'))

    def test_a_pupil_cannot_delete(self):
        self.assertEqual(Player.objects.filter(phone=PHONE).update(student=self.student), 1)
        self.assertIn('topilmadi', self.share())
        self.client.cookies.clear()
        self.sign_in()
        self.assertRedirects(self.client.post(self.url, {'answer': 'really'}), reverse('portal:profile'))
        self.assertTrue(Player.objects.filter(student=self.student).exists())
