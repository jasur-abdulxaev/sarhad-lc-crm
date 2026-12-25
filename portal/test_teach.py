"""The teacher's part of the Mini App (D66)."""
import uuid
from datetime import time, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from academics import lessons
from academics.models import AuditEvent, Enrollment, LessonSession, Room, SessionRoster, Student
from accounts.services import change_account_state
from gamification.models import CoinEntry, CoinWallet

from .models import Player
from .test_play import ANSWERS
from .tests import PortalMixin

PASSWORD = 'Sinov-parol-2026'


@override_settings(SECURE_SSL_REDIRECT=False)
class TeachTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        for user in (self.teacher, self.other, self.admin):
            user.set_password(PASSWORD)
            user.save()
        self.second = Student.objects.create(internal_code='S003', full_name='Second student',
            parent_contact='+998901112233', parent_contact_name='Guardian Two')
        Enrollment.objects.create(group=self.group, student=self.second, join_date=self.start)
        room = Room.objects.create(name='1-xona', capacity=9)
        self.lesson = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room.pk, local_date=self.today,
            starts_at=time(10), ends_at=time(11))
        self.tomorrow = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room.pk,
            local_date=self.today + timedelta(days=1), starts_at=time(10), ends_at=time(11))
        self.foreign_lesson = lessons.create_session(actor=self.admin, group_id=self.foreign_group.pk, room_id=room.pk,
            local_date=self.today, starts_at=time(12), ends_at=time(13))
        self.list = reverse('portal:teach-group', args=[self.group.pk])
        self.page = f'{self.list}?lesson={self.lesson.pk}'
        self.coins = reverse('portal:teach-coins', args=[self.group.pk, self.student.pk])

    def enter(self, code='teacher', password=PASSWORD, who='?who=teacher'):
        return self.client.post(reverse('portal:login') + who, {'code': code, 'password': password})

    def mark(self, row, **data):
        return self.client.post(self.page, {'version': row.version, **data}, headers={'X-Requested-With': 'fetch'})

    def balance(self):
        return CoinWallet.objects.get(pk=self.student.pk).balance

    def test_first_screen_has_three_doors(self):
        page = self.client.get(reverse('portal:home'))
        for text in ('Yangi foydalanuvchi', 'Sarhad o‘quvchisi', 'O‘qituvchiman', 'data-tg-enter'):
            self.assertContains(page, text)
        self.assertNotContains(page, 'class="tabs"')
        # After Telegram did not recognise the visitor the page must not ask again and again.
        self.assertNotContains(self.client.get(reverse('portal:home') + '?new=1'), 'data-tg-enter')

    def test_teacher_signs_in_through_either_door_and_leaves(self):
        for who, code in (('?who=teacher', 'teacher'), ('', 'TEACHER')):
            self.assertRedirects(self.enter(code=code, who=who), reverse('portal:teach'))
            self.assertRedirects(self.client.get(reverse('portal:home')), reverse('portal:teach'))
            self.assertRedirects(self.client.get(reverse('portal:join')), reverse('portal:teach'))
            self.assertGreater(self.client.session.get_expiry_age(), 29 * 24 * 60 * 60)
            self.assertRedirects(self.client.post(reverse('portal:logout')), reverse('portal:home'))
            self.assertRedirects(self.client.get(reverse('portal:teach')), reverse('portal:login') + '?who=teacher')

    def test_only_teachers_come_in(self):
        self.assertContains(self.enter(password='xato'), 'Login yoki parol')
        for code in ('admin', 'nobody'):
            self.assertContains(self.enter(code=code), 'Login yoki parol')
        self.assertNotIn('_auth_user_id', self.client.session)
        self.login_as(self.admin)  # a website session of the management opens nothing here
        self.assertEqual(self.client.get(reverse('portal:teach')).status_code, 302)
        self.client.logout()
        self.sign_in()
        for url in (reverse('portal:teach'), self.page, self.coins, reverse('portal:teach-pay')):
            self.assertRedirects(self.client.get(url), reverse('portal:login') + '?who=teacher')
        self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': 5})
        self.assertEqual(self.balance(), 100)

    def test_website_session_needs_one_tap_and_the_app_stays_for_others(self):
        self.login_as(self.teacher)
        self.assertContains(self.client.get(reverse('portal:home')), 'O‘qituvchiman')
        self.assertRedirects(self.client.get(reverse('portal:login') + '?who=teacher'), reverse('portal:teach'))

    def test_blocked_teacher_is_out_at_once(self):
        self.enter()
        change_account_state(actor=self.owner, target_id=self.teacher.pk, active=False, reason='Sinov')
        self.assertEqual(self.client.get(reverse('portal:teach')).status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_new_password_returns_to_the_app(self):
        self.teacher.must_change_password = True
        self.teacher.save()
        self.enter()
        self.assertRedirects(self.client.get(reverse('portal:teach')), reverse('password-change'))
        fresh = 'Yangi-parol-77-tog'
        self.assertRedirects(self.client.post(reverse('password-change'), {'old_password': PASSWORD, 'new_password1': fresh,
            'new_password2': fresh}), reverse('portal:teach'))

    def test_groups_and_lists_show_only_own_work(self):
        self.enter()
        page = self.client.get(reverse('portal:teach'))
        self.assertContains(page, self.list)
        self.assertContains(page, 'Davomat qilinmagan')
        self.assertNotContains(page, 'Foreign')
        # On a lesson day the list has the register; the phone is on the pupil's page.
        self.assertContains(self.client.get(self.list), 'Hammasi keldi')
        page = self.client.get(reverse('portal:teach-coins', args=[self.group.pk, self.second.pk]))
        self.assertContains(page, 'href="tel:+998901112233"')
        self.assertContains(page, '+998 90 111 22 33')
        self.assertContains(page, 'Guardian Two')
        for written, dialled in (('+7 900 123 45 67', '+79001234567'), ('901112233', '+998901112233'), ('998901112233', '+998901112233'),
                                 ('+998 (90) 111-22-33', '+998901112233')):
            Student.objects.filter(pk=self.second.pk).update(parent_contact=written)
            page = self.client.get(reverse('portal:teach-coins', args=[self.group.pk, self.second.pk]))
            self.assertContains(page, f'href="tel:{dialled}"')
            self.assertContains(page, '+998 90 111 22 33' if dialled.startswith('+998') else written)
        LessonSession.objects.filter(pk=self.lesson.pk).update(status='cancelled')
        self.assertContains(self.client.get(reverse('portal:teach')), 'Dars bekor qilingan')
        group = self.client.get(self.list)
        self.assertNotContains(group, 'Hammasi keldi')
        self.assertContains(group, 'tel:+998901112233')
        self.assertContains(group, '100 coin')
        for secret in ('PRIVATE-PHONE', 'PRIVATE-NOTES', '647301', '681301'):
            self.assertNotContains(group, secret)
        for url in (reverse('portal:teach-group', args=[self.foreign_group.pk]),
                    reverse('portal:teach-coins', args=[self.foreign_group.pk, self.foreign.pk]),
                    reverse('portal:teach-coins', args=[self.group.pk, self.foreign.pk])):
            self.assertEqual(self.client.get(url).status_code, 404, url)
            self.assertEqual(self.client.post(url, {'version': 1, 'key': uuid.uuid4(), 'amount': 5}).status_code, 404, url)

    def test_done_saves_and_leaves_the_group(self):
        self.enter()
        home = reverse('portal:teach')
        page = self.client.get(self.page)
        self.assertContains(page, f'data-done-url="{home}?saved={self.group.pk}"')
        self.assertContains(page, 'data-all-done hidden>Tayyor')  # only when everyone is marked
        self.assertNotContains(self.client.get(f'{home}?saved={self.group.pk}'), 'class="toast"')
        self.mark(self.lesson, all=1)
        self.assertContains(self.client.get(self.page), 'data-all-done>Tayyor')
        self.lesson.refresh_from_db()
        saved = self.client.post(self.page, {'version': self.lesson.version, f'mark-{self.student.pk}': 'absent',
            f'mark-{self.second.pk}': 'present', 'done': 1})
        self.assertRedirects(saved, f'{home}?saved={self.group.pk}')
        self.assertContains(self.client.get(saved.url), '<p class="toast" role="status">Saqlandi</p>')
        # The same day the register is still open; from the next day it is closed.
        self.assertContains(self.client.get(self.page), 'data-attendance')
        with patch('academics.lessons.tashkent_today', return_value=self.today + timedelta(days=1)):
            self.assertNotContains(self.client.get(self.page), 'data-attendance')
            self.assertEqual(self.mark(self.lesson, all=1).status_code, 404)
        self.assertEqual(SessionRoster.objects.get(session=self.lesson, student=self.student).mark, 'absent')

    def test_day_without_a_lesson_has_coins_but_no_register(self):
        LessonSession.objects.filter(pk=self.lesson.pk).update(local_date=self.today + timedelta(days=2))
        self.enter()
        self.assertContains(self.client.get(reverse('portal:teach')), 'bugun dars yo‘q')
        page = self.client.get(self.list)
        self.assertContains(page, 'Bu guruhda bugun dars yo‘q')
        self.assertNotContains(page, 'data-attendance')
        self.assertEqual(self.client.post(self.list, {'version': 1, 'all': 1}).status_code, 404)
        self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '5'})
        self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '-2'})
        self.assertEqual(self.balance(), 103)

    def test_only_todays_own_lesson_takes_marks(self):
        self.enter()
        for pk in (self.tomorrow.pk, self.foreign_lesson.pk, 'xato', ''):
            url = f'{self.list}?lesson={pk}'
            self.assertNotContains(self.client.get(url), 'Hammasi keldi')
            self.assertEqual(self.client.post(url, {'version': 1, 'all': 1}).status_code, 404, url)
        self.assertFalse(SessionRoster.objects.exclude(mark='unmarked').exists())

    def test_two_lessons_in_one_day_keep_their_own_register(self):
        second = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=self.lesson.room_id,
            local_date=self.today, starts_at=time(15), ends_at=time(16))
        self.enter()
        page = self.client.get(f'{self.list}?lesson={second.pk}')
        self.assertContains(page, f'action="?lesson={second.pk}"')
        self.assertContains(page, f'href="?lesson={self.lesson.pk}"')
        self.mark(self.lesson, all=1)
        self.assertEqual(set(SessionRoster.objects.filter(session=self.lesson).values_list('mark', flat=True)), {'present'})
        self.assertEqual(set(SessionRoster.objects.filter(session=second).values_list('mark', flat=True)), {'unmarked'})
        self.assertContains(self.client.get(reverse('portal:teach')), '2 / 4 belgilandi')

    def test_attendance_is_saved_tap_by_tap(self):
        self.enter()
        self.assertContains(self.client.get(self.page), 'Hammasi keldi')
        first = self.mark(self.lesson, **{f'mark-{self.student.pk}': 'absent'})
        self.assertEqual((first.status_code, first.json()), (200, {'version': self.lesson.version + 1}))
        stale = self.mark(self.lesson, **{f'mark-{self.second.pk}': 'present'})
        self.assertEqual(stale.status_code, 409)
        self.assertIn('error', stale.json())
        self.lesson.refresh_from_db()
        # «Everyone came» fills only the empty ones; the absent pupil stays absent.
        self.assertEqual(self.mark(self.lesson, all=1).status_code, 200)
        marks = dict(SessionRoster.objects.filter(session=self.lesson).values_list('student_id', 'mark'))
        self.assertEqual(marks, {self.student.pk: 'absent', self.second.pk: 'present'})
        self.assertEqual(AuditEvent.objects.filter(action='attendance.saved', actor=self.teacher).count(), 2)
        self.assertContains(self.client.get(reverse('portal:teach')), 'Davomat tayyor')
        self.lesson.refresh_from_db()
        for bad in ({f'mark-{self.foreign.pk}': 'present'}, {f'mark-{self.student.pk}': 'xato'}, {}):
            self.assertEqual(self.mark(self.lesson, **bad).status_code, 400, bad)
        # Without JavaScript the same page is a plain form.
        self.assertRedirects(self.client.post(self.page, {'version': self.lesson.version, f'mark-{self.student.pk}': 'present'}), self.page)

    def test_coins_are_given_once_and_never_go_below_zero(self):
        self.enter()
        key = uuid.uuid4()
        for _ in range(2):  # a double tap gives once; the list comes back with the new balance
            page = self.client.post(self.coins, {'key': key, 'amount': 5}, follow=True)
            self.assertEqual(page.redirect_chain[0][0], f'{self.list}?done=5#n-{self.student.pk}')
            self.assertContains(page, '<p class="toast" role="status">+5 coin berildi')
            self.assertContains(page, '105 coin</small>')
        self.assertEqual(self.balance(), 105)
        taken = self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '-7'}, follow=True)
        self.assertContains(taken, '<p class="toast" role="status">7 coin ayirildi')
        self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '-90'})
        self.assertEqual(self.balance(), 8)
        refused = self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '-9'})
        self.assertContains(refused, 'Mumkin emas: o‘quvchida 8 coin bor', status_code=400)
        # The field keeps what was typed, so only the number has to be corrected.
        self.assertContains(refused, 'value="-9"', status_code=400)
        for bad in ({'amount': '101'}, {'amount': '-101'}, {'amount': '0'}, {'amount': 'x'}, {}, {'amount': '5000'}):
            self.assertEqual(self.client.post(self.coins, {'key': uuid.uuid4(), **bad}).status_code, 400, bad)
        self.assertEqual(self.balance(), 8)
        self.assertEqual(CoinEntry.objects.filter(actor=self.teacher, kind='deduction').count(), 2)
        # From a register: back to the same lesson.
        self.assertContains(self.client.get(f'{self.coins}?lesson={self.lesson.pk}'), self.page)
        back = self.client.post(f'{self.coins}?lesson={self.lesson.pk}', {'key': uuid.uuid4(), 'amount': 10}, follow=True)
        self.assertContains(back, '<p class="toast" role="status">+10 coin berildi')
        self.assertContains(back, '18 coin</small>')
        self.assertEqual(self.client.get(self.coins + '?lesson=//x.uz&done=1e9').status_code, 200)

    def test_website_and_app_share_groups_and_coins(self):
        self.enter()
        journal = reverse('academics:teaching-group', args=[self.group.pk])
        self.client.post(self.coins, {'key': uuid.uuid4(), 'amount': '5'})
        self.assertContains(self.client.get(journal), '105')
        self.client.post(journal, {'action': 'coin', 'key': uuid.uuid4(), 'student_id': self.student.pk, 'amount': -3})
        self.assertContains(self.client.get(self.coins), 'data-balance="102"')
        self.assertContains(self.client.get(self.list), '102 coin</small>')
        # Both changes belong to the same group and teacher in the one coin history; the pupil sees them too.
        self.assertEqual(set(CoinEntry.objects.filter(actor=self.teacher).values_list('group_id', 'amount')), {(self.group.pk, 100), (self.group.pk, 5), (self.group.pk, -3)})
        self.client.post(reverse('portal:logout'))
        self.sign_in()
        self.assertContains(self.client.get(reverse('portal:coins')), '102')

    def test_profile_keeps_money_one_tap_away(self):
        self.enter()
        page = self.client.get(reverse('portal:teach-profile'))
        self.assertContains(page, 'English')
        self.assertNotContains(page, 'so‘m')
        self.assertContains(self.client.get(reverse('portal:teach-pay')), 'Sizga hisoblandi')

    def test_guest_link_still_goes_straight_to_the_questions(self):
        self.assertContains(self.client.get(reverse('portal:join') + '?friend=xato'), 'Keling, tanishamiz')
        self.assertRedirects(self.client.post(reverse('portal:join'), ANSWERS), reverse('portal:practice'))

    def test_guest_who_took_the_wrong_door_can_leave(self):
        self.client.post(reverse('portal:join'), {**ANSWERS, 'name': 'Own student', 'phone': '90 111 22 33'})
        guest = Player.objects.get()
        self.assertContains(self.client.get(reverse('portal:profile')), 'Hisobdan chiqish')
        self.assertRedirects(self.client.post(reverse('portal:logout')), reverse('portal:home') + '?new=1')
        page = self.client.get(reverse('portal:home'))
        self.assertContains(page, 'O‘qituvchiman')
        self.assertContains(page, 'Own student bo‘lib davom etish')
        self.assertNotContains(page, 'data-tg-enter')
        self.assertRedirects(self.client.get(reverse('portal:practice')), reverse('portal:join'))
        # Nothing is lost: one tap goes back.
        self.assertRedirects(self.client.post(reverse('portal:enter')), reverse('portal:home'))
        self.assertContains(self.client.get(reverse('portal:home')), 'Salom, Own student!')
        self.client.post(reverse('portal:logout'))
        # The right door: the results follow the pupil.
        Student.objects.filter(pk=self.student.pk).update(parent_contact='+998901112233')
        self.sign_in()
        guest.refresh_from_db()
        self.assertEqual(guest.student_id, self.student.pk)
        self.client.post(reverse('portal:logout'))
        self.assertRedirects(self.client.get(reverse('portal:home')), reverse('portal:login'))
        self.assertContains(self.client.get(reverse('portal:home') + '?new=1'), 'O‘qituvchiman')
