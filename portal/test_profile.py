"""Profile, reminders, feedback and the two-step rating choice (D52)."""
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Course, Enrollment, Group

from . import practice, rating, reminders
from .models import DailyQuiz, Feedback, Question, StudentAccess
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN='1:test')
class ProfileTests(PortalMixin, TestCase):
    def bank(self):
        for number in range(practice.SIZE):
            Question.objects.create(course=self.group.course, level=1, text=f'Savol {number}', option_1='a', option_2='b',
                option_3='c', option_4='d', answer=1, status='approved', approved_by=self.teacher)

    def test_pages_need_sign_in_and_show_only_the_pupil(self):
        names = ('profile', 'streak', 'league', 'feedback')
        for name in names:
            self.assertRedirects(self.client.get(reverse(f'portal:{name}')), reverse('portal:login'))
        self.assertRedirects(self.client.post(reverse('portal:reminders')), reverse('portal:login'))
        self.sign_in()
        for name in names:
            self.assertNotContains(self.client.get(reverse(f'portal:{name}')), self.foreign.full_name)
        page = self.client.get(reverse('portal:profile'))
        for text in (self.student.full_name, self.student.internal_code, self.group.name, reverse('portal:logout')):
            self.assertContains(page, text)
        self.assertNotContains(page, self.student.parent_contact)

    def test_menu_has_profile_and_coins_open_from_the_top(self):
        self.sign_in()
        page = self.client.get(reverse('portal:home')).content.decode()
        self.assertIn(reverse('portal:coins'), page)
        menu = page[page.rindex('<nav'):]
        self.assertIn(reverse('portal:profile'), menu)
        self.assertNotIn(reverse('portal:coins'), menu)

    def test_two_subjects_give_a_second_choice(self):
        self.sign_in()
        url = reverse('portal:rating')
        self.assertNotContains(self.client.get(url), 'class="chips')
        history = Course.objects.create(name='Tarix', monthly_price=1)
        group = Group.objects.create(name='Tarix-1', course=history, capacity=5, start_date=self.start, status='active', monthly_price=1)
        Enrollment.objects.create(group=group, student=self.student, join_date=self.start)
        page = self.client.get(url, {'by': 'group', 'id': group.pk})
        self.assertContains(page, 'chips-two')
        self.assertEqual(page.context['chosen'][1], 'Tarix-1')
        page = self.client.get(url, {'by': 'course', 'id': history.pk})
        self.assertEqual([page.context['chosen'][1], len(page.context['scopes'])], ['Tarix', 2])
        self.assertNotContains(page, 'by=league')

    def test_gap_is_what_the_pupil_needs_to_pass_the_next_place(self):
        data = rating.rating(self.student, 'course', self.group.course_id)
        above = [row['score'] for row in data['rows'] if row['score'] > data['mine']['score']]
        self.assertEqual(data['gap'], min(above) - data['mine']['score'] + 1 if above else 0)
        self.assertEqual(len(data['podium']) + len(data['rest']), len(data['rows']))

    def test_reminder_reaches_everybody_who_wants_it(self):
        self.bank()
        self.sign_in()
        access = StudentAccess.objects.filter(student=self.student)
        self.assertEqual(reminders.due(19), [])  # not opened in Telegram
        access.update(telegram_id=77)
        self.assertEqual([chat for chat, _ in reminders.due(19)], [77])
        self.client.post(reverse('portal:reminders'), {'on': '0'})
        self.assertEqual(reminders.due(19), [])
        self.client.post(reverse('portal:reminders'), {'on': '1'})
        with patch('portal.telegram.call') as call:
            call_command('send_reminders', hour=19, stdout=StringIO())
        self.assertEqual(call.call_args.args[1]['chat_id'], 77)
        self.client.get(reverse('portal:quiz'))
        self.assertEqual(DailyQuiz.objects.filter(student=self.student).update(finished_at=timezone.now()), 1)
        self.assertNotIn('Bugungi mashq tayyor', dict(reminders.due(19))[77])

    def test_blocked_bot_does_not_stop_the_command(self):
        self.bank()
        self.sign_in()
        StudentAccess.objects.update(telegram_id=77)
        with patch('portal.telegram.call', side_effect=OSError), self.assertLogs('portal.telegram', 'WARNING'):
            call_command('send_reminders', hour=19, stdout=StringIO())

    def test_feedback_is_limited_and_only_management_reads_it(self):
        self.sign_in()
        url = reverse('portal:feedback')
        self.assertEqual(self.client.post(url, {'text': ' '}).status_code, 400)
        for _ in range(3):
            self.assertRedirects(self.client.post(url, {'text': '<b>Zo‘r</b>'}), f'{url}?sent=1')
        self.assertEqual(self.client.post(url, {'text': 'yana'}).status_code, 400)
        self.assertEqual(Feedback.objects.count(), 3)
        Feedback.objects.update(created_at=timezone.now() - timedelta(days=2))
        self.assertEqual(self.client.post(url, {'text': 'ertaga'}).status_code, 302)
        inbox = reverse('portal:messages')
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(inbox).status_code, 403)
        self.login_as(self.admin)
        page = self.client.get(inbox)
        self.assertContains(page, '&lt;b&gt;Zo‘r')
        home = reverse('dashboard')
        self.assertContains(self.client.get(home), '4 ta yangi fikr')
        self.assertContains(self.client.get(home), 'nav-count')
        old = Feedback.objects.get(text='ertaga')
        seen = reverse('portal:message-seen', args=[old.pk])
        self.assertEqual(self.client.get(seen).status_code, 405)
        self.assertRedirects(self.client.post(seen), inbox)
        self.assertContains(self.client.get(home), '3 ta yangi fikr')
        self.assertEqual(list(self.client.get(inbox).context['page'])[-1], old)  # new ones stay on top
        Feedback.objects.update(seen_at=timezone.now())
        self.assertNotContains(self.client.get(home), 'yangi fikr')
        self.login_as(self.teacher)
        self.assertEqual(self.client.post(seen).status_code, 403)
        self.login_as(self.admin)
        self.assertContains(page, self.student.full_name)
