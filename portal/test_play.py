"""Guests, lives, the level test, the open rating and trial requests (D53)."""
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Course, Student
from gamification.models import CoinEntry

from . import play, practice, rating, reminders
from .models import DailyQuiz, GroupGuide, Player, Question, Round, TrialRequest
from .tests import TOKEN, PortalMixin, init_data

ANSWERS = {'name': 'Laylo', 'age': 3, 'gender': 'f', 'phone': '90 123 45 67', 'agree': 'on'}


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN)
class PlayTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.bank(self.course)

    def bank(self, course, each=6):
        rows = []
        for grade in range(1, 6):
            for number in range(each):
                row = Question(course=course, text=f'{course.name} {grade}-{number}', option_1='a', option_2='b', option_3='c',
                    option_4='d', answer=2, status='approved', approved_by=self.teacher, explanation='Izoh')
                row.set_grade(grade)
                rows.append(row)
        Question.objects.bulk_create(rows)

    def guest(self, name='Laylo', **extra):
        return Player.objects.create(**{'name': name, 'phone': '+998 90 123 45 67', 'age': 3, 'gender': 'f', **extra})

    def run_round(self, player, kind='practice', right=lambda number, question: True, course=None):
        row = play.start(player, course or self.course, kind)
        while not row.finished_at:
            position = len(row.answers)
            question = Question.objects.get(pk=row.questions[position])
            row = play.answer(player=player, round_id=row.pk, position=position, choice=2 if right(position, question) else 1)
        return row

    def join(self, **extra):
        return self.client.post(reverse('portal:join'), {**ANSWERS, **extra})

    def test_first_launch_is_asked_once(self):
        self.assertRedirects(self.client.get(reverse('portal:practice')), reverse('portal:join'))
        for bad in ({'phone': '123'}, {'name': 'bit.ly/x'}, {'name': '777'}, {'agree': ''}, {'age': 9}, {'gender': 'x'}):
            self.assertEqual(self.join(**bad).status_code, 400, bad)
        self.assertFalse(Player.objects.exists())
        for name in ('O‘ktam', "G'ayrat", 'Анора', 'Nur-Ali'):
            self.assertTrue(play_form(name).is_valid(), name)
        self.assertRedirects(self.join(), reverse('portal:practice'))
        player = Player.objects.get()
        self.assertEqual((player.name, player.phone, player.age, player.student), ('Laylo', '+998 90 123 45 67', 3, None))
        self.assertRedirects(self.client.get(reverse('portal:join')), reverse('portal:home'))
        self.assertContains(self.client.get(reverse('portal:home')), 'Salom, Laylo!')
        self.assertEqual(Student.objects.filter(full_name='Laylo').count(), 0)

    def test_telegram_guest_comes_back_without_questions(self):
        self.assertRedirects(self.client.post(reverse('portal:enter'), {'init_data': init_data(5)}), reverse('portal:home') + '?new=1')
        self.join(init_data=init_data(5))
        self.client.cookies.clear()
        self.assertRedirects(self.client.post(reverse('portal:enter'), {'init_data': init_data(5)}), reverse('portal:home'))
        self.client.cookies.clear()
        self.assertRedirects(self.client.post(reverse('portal:enter'), {'init_data': init_data(5, token='2:x')}), reverse('portal:home') + '?new=1')
        self.join(init_data=init_data(5))
        self.assertEqual(Player.objects.count(), 1)

    def test_many_new_accounts_from_one_address_are_stopped(self):
        with patch.dict('portal.play_views.JOIN_LIMITS', {'pair': 2, 'account': 2, 'ip': 2}):
            for expected in (302, 302, 429):
                self.client.cookies.clear()
                self.assertEqual(self.join().status_code, expected)
        self.assertEqual(Player.objects.count(), 2)

    def test_guest_sees_no_pupil_pages(self):
        self.join()
        for name in ('coins', 'quiz', 'league', 'feedback'):
            self.assertRedirects(self.client.get(reverse(f'portal:{name}')), reverse('portal:login'))
        self.assertRedirects(self.client.get(reverse('portal:order', args=[self.reward.pk])), reverse('portal:login'))
        for by in ('group', 'course'):
            page = self.client.get(reverse('portal:rating'), {'by': by})
            self.assertContains(page, 'qulflangan')
            self.assertNotContains(page, self.student.full_name)
        for name in ('rating', 'profile', 'badges', 'streak', 'shop', 'premium', 'practice'):
            self.assertEqual(self.client.get(reverse(f'portal:{name}')).status_code, 200, name)
        self.assertEqual(self.client.get(reverse('portal:leads')).status_code, 302)

    def test_lives_run_out_and_come_back(self):
        player = self.guest()
        self.run_round(player, right=lambda number, question: False)
        player.refresh_from_db()
        half = play.hearts(player)
        self.assertEqual((half['count'], half['label'], [piece['state'] for piece in half['pieces']]), (9, '4,5', ['on'] * 9 + ['next']))
        self.assertEqual((half['next_at'], half['full_at']), (player.lives_at + play.REFILL + timedelta(seconds=59),) * 2)
        self.client.post(reverse('portal:join'), ANSWERS)
        page = self.client.get(reverse('portal:practice'))
        self.assertContains(page, 'data-life data-count="10"')
        self.assertContains(page, 'Yuragingiz to‘la')
        self.assertContains(self.client.get(reverse('portal:shop')), 'data-life data-count="10"')
        for _ in range(9):  # five mistakes cost as much as one
            self.run_round(player, right=lambda number, question: False)
        player.refresh_from_db()
        self.assertEqual(play.hearts(player)['count'], 0)
        with self.assertRaises(ValidationError) as caught:
            play.start(player, self.course, 'practice')
        self.assertEqual(caught.exception.code, 'lives')
        later = timezone.now() + play.REFILL
        self.assertEqual(play.hearts(player, later)['count'], 1)
        self.assertEqual(play.hearts(player, later + 9 * play.REFILL), {**play.hearts(player, later + 9 * play.REFILL), 'count': 10, 'wait': 0, 'next_at': 0})
        self.assertTrue(play.start(player, self.course, 'level'))  # the level test needs no lives

    def test_perfect_rounds_are_free_three_times_a_day(self):
        player = self.guest()
        left = []
        for _ in range(5):
            self.run_round(player, right=lambda number, question: True)
            player.refresh_from_db()
            left.append(play.hearts(player)['count'])
        self.assertEqual(left, [10, 10, 10, 9, 8])

    def test_pupil_has_no_life_limit_and_gets_no_coins_for_play(self):
        self.sign_in()
        self.client.get(reverse('portal:practice'))
        player, coins = Player.objects.get(), CoinEntry.objects.count()
        for _ in range(3):
            self.run_round(player, right=lambda number, question: False)
        self.assertIsNone(play.hearts(player))
        self.assertEqual((CoinEntry.objects.count(), practice.total_xp(self.student)), (coins, 15))
        Student.objects.filter(pk=self.student.pk).update(status='left', left_on=self.today)
        self.assertIsNotNone(play.hearts(Player.objects.get()))

    def test_repeated_tap_and_other_players(self):
        player, other = self.guest(), self.guest('Islom')
        row = play.start(player, self.course, 'practice')
        self.assertEqual(play.start(player, self.course, 'practice').pk, row.pk)
        play.answer(player=player, round_id=row.pk, position=0, choice=1)
        row = play.answer(player=player, round_id=row.pk, position=0, choice=2)
        self.assertEqual((row.right, len(row.answers)), (0, 1))
        with self.assertRaises(ValidationError):
            play.answer(player=player, round_id=row.pk, position=3, choice=2)
        with self.assertRaises(Round.DoesNotExist):
            play.answer(player=other, round_id=row.pk, position=1, choice=2)
        player.refresh_from_db()
        self.assertEqual(play.hearts(player)['count'], 9)

    def test_level_test_finds_the_level(self):
        for real in range(1, 6):
            player = self.guest(f'Bola {real}')
            row = self.run_round(player, 'level', lambda number, question, real=real: question.step <= real)
            self.assertLessEqual(abs(row.grade - real), 1, (real, row.grade))
            self.assertEqual((len(set(row.questions)), play.start(player, self.course, 'level').pk), (10, row.pk))  # once a day
        self.assertEqual(self.run_round(self.guest('Nol'), 'level', lambda number, question: False).grade, 1)
        self.assertEqual(self.run_round(self.guest('Hammasi'), 'level').grade, 5)

    def test_daily_xp_is_capped(self):
        player = self.guest()
        for _ in range(9):
            self.run_round(player)
        self.assertEqual(play.total_xp(player), play.XP_DAY)

    def test_open_rating_top_100_and_own_place(self):
        Round.objects.bulk_create([Round(player=self.guest(f'Bola {chr(65 + number % 26)}{number}'), course=self.course, kind='practice',
            day=self.today, xp=200 - number, finished_at=timezone.now()) for number in range(101)])
        me = self.guest('Doniyor')
        self.assertIsNone(rating.overall(me)['mine']['rank'])
        with patch('portal.play.tashkent_today', return_value=self.today):
            self.run_round(me)
        with patch('portal.rating.tashkent_today', return_value=self.today):
            board = rating.overall(me)
            self.assertEqual((len(board['rows']), board['mine']['rank'], board['outside'], board['gap']), (100, 102, True, 86))
            DailyQuiz.objects.create(student=self.student, course=self.course, day=self.today, xp=500)
            first = rating.overall(me)['rows'][0]
            self.assertEqual((first['member'], first['score']), (True, 500))
            self.assertNotEqual(first['name'], self.student.full_name)  # strangers see one initial
            Player.objects.create(student=self.student, name=self.student.full_name, hidden_at=timezone.now())
            self.assertEqual(rating.overall(me)['rows'][0]['score'], 200)
        with patch('portal.rating.tashkent_today', return_value=self.today + timedelta(days=7)):
            self.assertEqual(rating.overall(me)['rows'], [])

    def test_only_a_real_free_group_is_offered(self):
        self.assertEqual(play.groups_for(self.course, 3), [])  # the teacher said nothing yet
        GroupGuide.objects.create(group=self.group, grade_from=2, grade_to=3, topic='Present Simple', updated_by=self.teacher)
        self.group.capacity = 9
        self.group.save()
        self.assertEqual([row['topic'] for row in play.groups_for(self.course, 3)], ['Present Simple'])
        self.assertEqual(play.groups_for(self.course, 5), [])
        self.group.capacity = 1
        self.group.save()
        self.assertEqual(play.groups_for(self.course, 3), [])

    def test_from_level_test_to_the_administrators_list(self):
        GroupGuide.objects.create(group=self.group, grade_from=1, grade_to=5, topic='Present Simple', updated_by=self.teacher)
        self.group.capacity = 9
        self.group.save()
        self.join()
        page = self.client.post(reverse('portal:begin', args=[self.course.pk, 'level']), follow=True)
        for position in range(play.TEST_SIZE):
            self.assertNotContains(page, 'Izoh')
            page = self.client.post(page.request['PATH_INFO'], {'position': position, 'choice': 1})
        for text in ('Ajoyib boshlanish', 'birinchi qadamni', 'Present Simple', self.group.name):
            self.assertContains(page, text)
        self.assertNotContains(page, 'Noto‘g‘ri')
        ask = reverse('portal:trial', args=[self.course.pk])
        for _ in range(2):
            self.assertContains(self.client.post(ask, {'group': self.group.pk}), 'Yozildingiz')
        lead = TrialRequest.objects.get()
        self.assertEqual((lead.group, lead.grade, lead.status), (self.group, 1, 'new'))
        self.client.cookies.clear()
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(reverse('portal:leads')).status_code, 403)
        self.assertEqual(self.client.post(reverse('portal:lead-decide', args=[lead.pk]), {'status': 'called'}).status_code, 403)
        self.login_as(self.admin)
        for show in ('open', 'all', 'guests'):
            self.assertContains(self.client.get(reverse('portal:leads'), {'show': show}), '+998 90 123 45 67')
        self.client.post(reverse('portal:lead-decide', args=[lead.pk]), {'status': 'declined'})
        lead.refresh_from_db()
        self.assertEqual((lead.status, lead.handled_by), ('declined', self.admin))
        self.assertNotContains(self.client.get(reverse('portal:leads')), 'Laylo')
        self.client.post(reverse('portal:player-hide', args=[lead.player_id]))
        self.assertIsNotNone(Player.objects.get().hidden_at)

    def test_teacher_describes_only_own_groups(self):
        url, data = reverse('portal:guides'), {'grade_from': 1, 'grade_to': 2, 'topic': 'Alifbo'}
        self.login_as(self.teacher)
        self.assertNotContains(self.client.get(url), self.foreign_group.name)
        self.assertEqual(self.client.post(url, {**data, 'group': self.foreign_group.pk}).status_code, 404)
        self.assertEqual(self.client.post(url, {**data, 'group': self.group.pk, 'grade_from': 4}).status_code, 400)
        self.assertRedirects(self.client.post(url, {**data, 'group': self.group.pk}), url)
        self.assertEqual(GroupGuide.objects.get().updated_by, self.teacher)
        self.login_as(self.admin)
        self.assertContains(self.client.get(url), self.foreign_group.name)

    def test_practice_in_the_browser(self):
        self.join()
        page = self.client.post(reverse('portal:begin', args=[self.course.pk, 'practice']), follow=True)
        path = page.request['PATH_INFO']
        self.assertNotContains(page, 'Izoh')
        self.assertContains(self.client.post(path, {'position': 0, 'choice': 1}), 'Izoh')
        self.assertEqual(self.client.post(path, {'position': 1}).status_code, 400)
        for position in range(1, play.SIZE):
            self.assertContains(self.client.post(path, {'position': position, 'choice': 2}), 'To‘g‘ri!')
        self.assertContains(self.client.get(path), '4/5')
        self.assertContains(self.client.get(reverse('portal:home')), '1')
        self.client.cookies.clear()
        self.join(name='Islom')
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_guest_reminder(self):
        player = self.guest(telegram_id=9)
        self.assertEqual([chat for chat, _ in reminders.due(19)], [9])
        self.run_round(player)
        self.assertIn('bugun ham joyida', dict(reminders.due(19))[9])

    def test_bank_gives_old_questions_their_new_step(self):
        subject = Course.objects.create(name='Matematika', monthly_price=1)
        call_command('load_questions', 'matematika', course='Matematika', stdout=StringIO())
        rows = Question.objects.filter(course=subject)
        self.assertEqual(rows.count(), 100)
        rows.update(grade=None, level=1)
        call_command('load_questions', 'matematika', course='Matematika', stdout=StringIO())
        self.assertEqual([rows.filter(grade=grade).count() for grade in range(1, 6)], [20] * 5)


def play_form(name):
    from .forms import JoinForm
    return JoinForm({**ANSWERS, 'name': name})
