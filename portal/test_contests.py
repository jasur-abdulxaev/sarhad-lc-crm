from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Course, Enrollment, Group, Student
from gamification.models import CoinEntry, CoinWallet
from . import contests, practice, rating, services
from .models import Contest, ContestEntry, DailyQuiz, Question
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class ContestTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.course = self.group.course
        self.sign_in()
        Question.objects.bulk_create([Question(course=self.course, level=1, answer=2, status='approved', approved_by=self.admin,
            text=f'Savol {number}', option_1='a', option_2='b', option_3='c', option_4='d') for number in range(16)])

    def open(self, days=3, prizes=(50, 30, 20), **extra):
        return contests.create(**{'actor': self.admin, 'course': self.course, 'level': 2, 'starts_on': self.today,
            'ends_on': self.today + timedelta(days=days), 'prizes': prizes, **extra})

    def later(self, days):
        return patch('portal.contests.tashkent_today', return_value=self.today + timedelta(days=days))

    def pupil(self, name, group=None):
        student = Student.objects.create(full_name=name, internal_code=f'T-{name}', status='active')
        Enrollment.objects.create(group=group or self.group, student=student, join_date=self.start)
        services.give_access(actor=self.admin, student_id=student.pk)
        return student

    def play(self, contest, student, right, seconds=60):
        entry = contests.begin(student=student, contest=contest)
        ContestEntry.objects.filter(pk=entry.pk).update(started_at=timezone.now() - timedelta(seconds=seconds))
        answers = {pk: 2 if number < right else 1 for number, pk in enumerate(contest.questions)}
        return contests.submit(student=student, contest=contest, answers=answers)

    def test_pupil_plays_once_in_the_browser(self):
        contest = self.open()
        url = reverse('portal:contest', args=[contest.pk])
        self.assertContains(self.client.get(reverse('portal:home')), 'Qatnashish')
        self.assertContains(self.client.get(url), 'Boshlash')
        self.assertRedirects(self.client.post(url, {'action': 'begin'}), url)
        page = self.client.get(url)
        self.assertEqual(len(page.context['questions']), 10)
        self.assertNotContains(page, 'Javob:')
        data = {f'q-{pk}': 2 for pk in contest.questions[:7]} | {'q-bad': 2, 'action': 'submit'}
        self.assertRedirects(self.client.post(url, data), url)
        self.client.post(url, {f'q-{pk}': 2 for pk in contest.questions})  # a second try changes nothing
        self.assertEqual(ContestEntry.objects.get().right, 7)
        page = self.client.get(url)
        self.assertContains(page, '7/10')
        self.assertNotContains(page, 'To‘g‘ri javoblar')  # others may still be playing
        with patch('portal.contest_views.tashkent_today', return_value=self.today + timedelta(days=4)):
            self.assertContains(self.client.get(url), 'To‘g‘ri javoblar')

    def test_other_subject_and_cancelled_are_closed(self):
        other = Course.objects.create(name='Tarix', monthly_price=1)
        foreign = Contest.objects.create(course=other, starts_on=self.today, ends_on=self.today)
        self.assertEqual(self.client.get(reverse('portal:contest', args=[foreign.pk])).status_code, 404)
        contest = self.open()
        contests.cancel(actor=self.admin, contest_id=contest.pk)
        self.assertEqual(self.client.get(reverse('portal:contest', args=[contest.pk])).status_code, 404)
        with self.assertRaises(ValidationError):
            contests.begin(student=self.student, contest=contest)

    def test_late_answers_do_not_count(self):
        entry = self.play(self.open(), self.student, right=10, seconds=contests.MINUTES * 60 + contests.GRACE + 5)
        self.assertEqual((entry.right, entry.answers), (0, {}))

    def test_award_order_once_and_money(self):
        contest = self.open()
        slow, fast, weak = (self.pupil(name) for name in ('Sekin', 'Tez', 'Kuchsiz'))
        self.play(contest, self.student, 9)
        self.play(contest, slow, 8, seconds=300)
        self.play(contest, fast, 8, seconds=100)
        self.play(contest, weak, 4)
        with self.assertRaises(ValidationError):
            contests.award(actor=self.admin, contest_id=contest.pk)  # still open
        balance = CoinWallet.objects.get(pk=self.student.pk).balance
        score = rating.rating(self.student, 'group', self.group.pk)['mine']['score']
        with self.later(4):
            with self.assertRaises(PermissionDenied):
                contests.award(actor=self.teacher, contest_id=contest.pk)
            for _ in range(2):
                contests.award(actor=self.admin, contest_id=contest.pk)
        self.assertEqual(dict(contest.entries.values_list('student', 'prize')),
            {self.student.pk: 50, fast.pk: 30, slow.pk: 20, weak.pk: 0})
        self.assertEqual(self.reconcile(), balance + 50)
        self.assertEqual(CoinEntry.objects.filter(kind='admin_adjustment').count(), 3)
        self.assertEqual(rating.rating(self.student, 'group', self.group.pk)['mine']['score'], score)
        self.assertContains(self.client.get(reverse('portal:coins')), 'Kontest:')
        with self.assertRaises(ValidationError):
            contests.cancel(actor=self.admin, contest_id=contest.pk)

    def test_weak_winner_gets_nothing_and_places_do_not_skip(self):
        contest = self.open()
        self.play(contest, self.student, 4)
        with self.later(4):
            contests.award(actor=self.admin, contest_id=contest.pk)
        self.assertFalse(ContestEntry.objects.filter(prize__gt=0).exists())

    def test_running_attempt_delays_the_award(self):
        contest = self.open(days=0)
        contests.begin(student=self.student, contest=contest)
        with self.later(1):
            self.assertFalse(contests.ready_to_award(contest))
            ContestEntry.objects.update(started_at=timezone.now() - timedelta(minutes=30))
            self.assertTrue(contests.ready_to_award(contest))

    def test_create_rules(self):
        self.open()
        other = Course.objects.create(name='Tarix', monthly_price=1)
        for bad in ({}, {'starts_on': self.today - timedelta(days=1)}, {'course': other}, {'prizes': (20, 30, 50)},
                {'prizes': (101, 1, 1)}, {'days': 14}):
            with self.subTest(bad), self.assertRaises(ValidationError):
                self.open(**bad)
        with self.assertRaises(PermissionDenied):
            self.open(actor=self.teacher)
        Contest.objects.update(cancelled_at=timezone.now())
        with patch('portal.contests.MONTHLY_PRIZES', 120):
            self.open()
            with self.assertRaisesMessage(ValidationError, 'Oylik chegara'):
                Contest.objects.filter(cancelled_at__isnull=True).update(course=other)
                self.open()

    def test_daily_quiz_does_not_reveal_contest_questions(self):
        contest = self.open()
        quiz = practice.start(self.student)
        used = {str(pk) for pk in quiz.answers.values_list('question', flat=True)}
        self.assertFalse(used & set(contest.questions))

    def test_staff_page(self):
        url = reverse('portal:contests')
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.login_as(self.admin)
        data = {'course': self.course.pk, 'level': 2, 'starts_on': self.today.isoformat(), 'ends_on': self.today.isoformat(),
            'prize_1': 50, 'prize_2': 30, 'prize_3': 20}
        self.assertEqual(self.client.post(url, {**data, 'prize_1': 500}).status_code, 400)
        self.assertRedirects(self.client.post(url, data), url)
        contest = Contest.objects.get()
        self.assertContains(self.client.get(url), 'Davom etmoqda')
        self.assertEqual(self.client.post(reverse('portal:contest-decide', args=[contest.pk, 'pay'])).status_code, 404)
        with self.later(1):
            self.client.post(reverse('portal:contest-decide', args=[contest.pk, 'award']))
        self.assertContains(self.client.get(url), 'Yakunlangan')

    def test_league_is_per_pupil_and_needs_three(self):
        small = Group.objects.create(course=self.course, name='Kichik', status='active', start_date=self.start,
            monthly_price=1, capacity=10)
        big = Group.objects.create(course=self.course, name='Katta', status='active', start_date=self.start,
            monthly_price=1, capacity=10)
        pupils = [self.pupil(f'K{number}', big) for number in range(4)]
        lonely = self.pupil('Yakka', small)
        for student, right in ((pupils[0], 4), (pupils[1], 4), (lonely, 5)):
            DailyQuiz.objects.create(student=student, course=self.course, day=self.today, right=right)
        rows = {row['name']: row for row in rating.league(pupils[0], self.course.pk)}
        self.assertNotIn('Kichik', rows)
        self.assertEqual((rows['Katta']['score'], rows['Katta']['rank'], rows['Katta']['me']), (2.0, 1, True))
        self.assertEqual(rating.league(pupils[0], self.course.pk, last_week=True)[0]['score'], 0)
        self.assertContains(self.client.get(reverse('portal:rating'), {'by': 'league'}), 'Katta')
