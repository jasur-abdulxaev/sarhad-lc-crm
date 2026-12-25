"""Coins for an invited friend who enrols (D57)."""
from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import AuditEvent, Enrollment, Student
from gamification.models import CoinEntry, CoinWallet

from . import invites, play
from .models import Invite, InviteOffer, Player
from .test_play import ANSWERS
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class InviteTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.inviter = Player.objects.create(student=self.student, name=self.student.full_name)
        CoinWallet.objects.get_or_create(student=self.student)
        self.before = self.balance()

    def balance(self):
        return CoinWallet.objects.get(pk=self.student.pk).balance

    def friend(self):
        self.client.cookies.clear()
        self.client.post(reverse('portal:join'), {**ANSWERS, 'friend': str(self.inviter.pk)})
        return Invite.objects.latest('created_at')

    def pupil(self, code='SLC-90001', phone='', parent='+998 90 123 45 67', enrol=True, **extra):
        student = Student.objects.create(internal_code=code, full_name='Islom Karimov', phone=phone, parent_contact=parent,
            parent_contact_name='Karim Karimov', **extra)
        if enrol:
            Enrollment.objects.create(group=self.group, student=student, join_date=self.today)
        return student

    def test_link_brings_a_friend_only_once_and_only_from_a_pupil(self):
        page = self.client.get(reverse('portal:join') + f'?friend={self.inviter.pk}')
        self.assertContains(page, 'chaqirdi')
        self.assertContains(page, 'name="friend"')
        row = self.friend()
        self.assertEqual((row.inviter, row.amount, row.paid_at), (self.student, invites.DEFAULT, None))
        self.client.post(reverse('portal:join'), {**ANSWERS, 'friend': str(self.inviter.pk)})  # already playing
        self.assertEqual(Invite.objects.count(), 1)
        for value in ('bad', '', None):
            self.assertIsNone(invites.inviter_of(value))
        Student.objects.filter(pk=self.student.pk).update(status='left', left_on=self.today)
        self.assertIsNone(invites.inviter_of(str(self.inviter.pk)))

    def test_paid_once_after_the_friend_enrols(self):
        row, other = self.friend(), self.friend()
        self.assertEqual(invites.ready_count(), 0)
        student = self.pupil(parent=row.friend.phone)
        self.assertEqual(invites.ready_count(), 2)  # one phone, two arrivals: only one of them will be paid
        self.assertEqual(self.balance(), self.before)  # never by itself
        for _ in range(2):
            invites.pay(actor=self.admin, invite_id=row.pk, code=student.internal_code.lower())
        self.assertEqual(self.balance(), self.before + invites.DEFAULT)
        entry = CoinEntry.objects.get(reason__startswith=invites.REASON)
        self.assertEqual((entry.kind, entry.actor), ('admin_adjustment', self.admin))  # outside the lesson rating
        self.assertEqual(AuditEvent.objects.filter(action='invite.paid').count(), 1)
        self.assertEqual(invites.ready_count(), 0)
        with self.assertRaisesMessage(ValidationError, 'allaqachon'):
            invites.pay(actor=self.admin, invite_id=other.pk, code=student.internal_code)
        self.assertEqual(invites.with_matches([other])[0].matches, [])

    def test_wrong_friends_are_refused(self):
        old = self.pupil('SLC-90002')
        row = self.friend()
        waiting = self.pupil('SLC-90003', enrol=False)
        later = self.pupil('SLC-90004', enrol=False)
        Enrollment.objects.create(group=self.group, student=later, join_date=self.today + timedelta(days=1))
        for code, text in (('SLC-1', 'topilmadi'), ('', 'topilmadi'), (self.student.internal_code, 'o‘zi'), (old.internal_code, 'oldin'),
                (waiting.internal_code, 'o‘qimayapti'), (later.internal_code, 'o‘qimayapti')):
            with self.assertRaisesMessage(ValidationError, text):
                invites.pay(actor=self.admin, invite_id=row.pk, code=code)
        self.assertEqual((invites.ready_count(), self.balance()), (0, self.before))
        good = self.pupil('SLC-90005')
        Student.objects.filter(pk=self.student.pk).update(status='left', left_on=self.today)
        with self.assertRaisesMessage(ValidationError, 'faol'):
            invites.pay(actor=self.admin, invite_id=row.pk, code=good.internal_code)

    def test_staff_pages(self):
        row = self.friend()
        student = self.pupil(parent=row.friend.phone)
        pay, offer = reverse('portal:invite-pay', args=[row.pk]), reverse('portal:invite-offer')
        self.login_as(self.teacher)
        self.assertEqual([self.client.post(path).status_code for path in (pay, offer)], [403, 403])
        self.login_as(self.admin)
        self.assertContains(self.client.get(reverse('portal:leads') + '?show=invites'), f'O‘qiyapti: {student.full_name}')
        for bad in ('0', '-5', '1001', 'x', '٥', ''):
            self.client.post(offer, {'amount': bad})
        self.assertEqual(InviteOffer.objects.count(), 0)
        self.client.post(offer, {'amount': '80'})
        self.assertEqual(invites.amount(), 80)
        self.client.post(pay, {'code': student.internal_code})
        self.assertEqual(self.balance(), self.before + invites.DEFAULT)  # what was promised when the friend came
        self.assertContains(self.client.get(reverse('portal:leads') + '?show=invites'), 'Berildi')

    def test_pupil_pages(self):
        row = self.friend()
        self.assertNotContains(self.client.get(reverse('portal:friends')), 'Administrator tasdiqlagach')  # a guest has no coins
        self.client.cookies.clear()
        self.sign_in()
        page = self.client.get(reverse('portal:friends'))
        self.assertContains(page, f'?friend={self.inviter.pk}')
        self.assertContains(page, row.friend.name)
        self.assertNotContains(page, row.friend.phone)
        self.assertContains(self.client.get(reverse('portal:profile')), f'+{invites.DEFAULT}')
        invites.pay(actor=self.admin, invite_id=row.pk, code=self.pupil().internal_code)
        self.assertContains(self.client.get(reverse('portal:coins')), 'Taklif: ')

    def test_guests_friend_fills_the_lives_and_gives_no_coins(self):
        self.assertEqual(invites.DEFAULT, 1)
        guest = Player.objects.create(name='Laylo Karimova', phone='+998 90 765 43 21', age=3, gender='f', telegram_id=55,
            lives=0, lives_at=timezone.now())
        url = reverse('portal:join') + f'?friend={guest.pk}'
        self.assertContains(self.client.get(url), 'Laylo')
        self.assertNotContains(self.client.get(url), 'Karimova')
        with override_settings(TELEGRAM_BOT_TOKEN='1:x'), patch('portal.telegram.send') as send, self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse('portal:join'), {**ANSWERS, 'friend': str(guest.pk)})
        self.assertEqual(send.call_args.args[0], 55)
        guest.refresh_from_db()
        self.assertEqual((play.hearts(guest)['count'], Invite.objects.count(), self.balance()), (play.HALVES, 0, self.before))
        page = self.client.get(reverse('portal:friends'))
        self.assertContains(page, '100%')
        self.assertContains(page, 'faqat Sarhad o‘quvchilariga')
        self.assertContains(self.client.get(reverse('portal:profile')), 'Do‘stni taklif qilish')

    def test_own_number_does_not_fill_the_lives(self):
        guest = Player.objects.create(name='Laylo', phone=ANSWERS['phone'], age=3, gender='f', lives=0, lives_at=timezone.now())
        self.client.post(reverse('portal:join'), {**ANSWERS, 'friend': str(guest.pk)})
        self.assertEqual(Player.objects.filter(student__isnull=True).count(), 2)
        guest.refresh_from_db()
        self.assertEqual(play.hearts(guest)['count'], 0)
