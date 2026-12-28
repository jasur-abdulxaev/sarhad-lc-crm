from datetime import time, timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import AuditEvent, Course, Enrollment, Group, LessonSession, Room, SessionRoster
from gamification.models import CoinEntry
from . import awards, practice, quests
from .models import DailyQuiz, Invite, Player, Question, QuizAnswer, Round
from .questions import read_bank
from .tests import PortalMixin

BANK = Path(__file__).parent / 'bank'


@override_settings(SECURE_SSL_REDIRECT=False)
class PracticeTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.course = self.group.course
        self.sign_in()

    def questions(self, count=8, course=None, level=1, status='approved'):
        return Question.objects.bulk_create([Question(course=course or self.course, level=level, answer=2, status=status,
            text=f'Savol {level}-{number}', option_1='a', option_2='b', option_3='c', option_4='d',
            approved_by=self.admin if status == 'approved' else None) for number in range(count)])

    def play(self, day, wrong=0):
        with patch('portal.practice.tashkent_today', return_value=day):
            quiz = practice.start(self.student)
            for number, row in enumerate(quiz.answers.all()):
                practice.answer(student=self.student, answer_id=row.pk, choice=1 if number < wrong else 2)
        quiz.refresh_from_db()
        return quiz

    def test_whole_day_in_the_browser(self):
        self.questions()
        url = reverse('portal:quiz')
        coins = CoinEntry.objects.count()
        self.assertContains(self.client.get(reverse('portal:home')), 'Bugungi 5 savolni yechish')
        for number in range(5):
            row = self.client.get(url).context['row']
            page = self.client.post(url, {'answer': row.pk, 'choice': 1 if number == 0 else 2})
            self.assertContains(page, 'Noto‘g‘ri' if number == 0 else 'To‘g‘ri!')
            self.client.post(url, {'answer': row.pk, 'choice': 2})  # a second tap changes nothing
        quiz = DailyQuiz.objects.get()
        self.assertEqual((quiz.right, quiz.xp), (4, 4 * 2 + 5))
        self.assertContains(self.client.get(url), '4/5')
        self.assertContains(self.client.get(reverse('portal:home')), 'Bugun 4/5')
        self.assertContains(self.client.get(reverse('portal:badges')), 'Bilimdon')
        self.assertEqual(CoinEntry.objects.count(), coins)  # XP never becomes coins

    def test_ten_marked_lessons_in_a_row_earn_the_badge(self):
        room = Room.objects.create(name='Nishon xonasi', capacity=20)
        rows = [LessonSession.objects.create(group=self.group, teacher=self.teacher, room=room, starts_at=time(9), ends_at=time(10),
            local_date=self.today - timedelta(days=11 - number)) for number in range(11)]
        SessionRoster.objects.bulk_create([SessionRoster(session=row, student=self.student, mark='present') for row in rows])
        player = Player.objects.create(student=self.student, name='Imrona')
        have = lambda: next(row for row in awards.of(player)['centre'] if row['name'] == 'Intizomli')  # noqa: E731
        SessionRoster.objects.filter(session=rows[5]).update(mark='absent')
        self.assertEqual((have()['level'], have()['have'], have()['goal']), (1, 5, 10))
        LessonSession.objects.filter(pk=rows[5].pk).update(status='cancelled')  # a lesson that was not held breaks nothing
        self.assertEqual((have()['level'], have()['have'], have()['goal']), (2, 10, 30))

    def rounds(self, player, kind, right, days=1, each=1):
        now = timezone.now()
        Round.objects.bulk_create([Round(player=player, course=self.course, kind=kind, day=self.today - timedelta(days=day), right=right,
            finished_at=now) for day in range(days) for _ in range(each)])

    def test_badge_levels_of_a_guest_and_a_pupil(self):
        guest = Player.objects.create(name='Laylo')
        found = awards.of(guest)
        self.assertEqual((found['done'], found['all'], found['locked'], found['centre'], found['rank']['level']), (0, 30, 4, [], 0))
        self.rounds(guest, 'practice', 5, days=2, each=10)  # a day counts up to 30 answers and 3 perfect rounds
        self.rounds(guest, 'sprint', 3, each=4)
        self.rounds(guest, 'spell', 0, each=3)  # a game without one right answer does not count
        self.rounds(guest, quests.QUEST, 0)
        Round.objects.create(player=guest, course=self.course, kind='practice', day=self.today, right=5)  # not finished
        found = awards.of(guest)
        self.assertEqual([(row['name'], row['level'], row['have'], row['goal']) for row in found['play']],
            [('Olov', 0, 2, 3), ('Bilimdon', 1, 60, 250), ('Bexato', 1, 6, 10), ('O‘yinchi', 0, 4, 5), ('Vazifachi', 1, 1, 10)])
        self.assertEqual((found['done'], found['near']['name']), (3, 'O‘yinchi'))
        self.assertEqual(([row['name'] for row in found['best']], found['more']), (['Bilimdon', 'Bexato', 'Vazifachi'], 0))
        self.assertEqual(found['rank']['points'], 2 * 10 + 60 + 4 * 3 + 15)

        player = Player.objects.create(student=self.student, name='Imrona')  # has 100 coins from a lesson
        DailyQuiz.objects.create(student=self.student, course=self.course, day=self.today, right=5, finished_at=timezone.now())
        found = awards.of(player)
        self.assertEqual([row['level'] for row in found['play'] + found['centre']], [0, 0, 1, 0, 0, 0, 0, 1, 0])
        self.assertEqual((found['all'], found['locked']), (52, 0))
        friend = Player.objects.create(name='Islom')
        invite = Invite.objects.create(friend=friend, inviter=self.student, amount=1)
        self.assertEqual(awards.of(player)['centre'][3]['have'], 0)  # an empty account
        Invite.objects.filter(pk=invite.pk).update(student=self.foreign)
        self.assertEqual(awards.of(player)['centre'][3]['have'], 1)
        Invite.objects.filter(pk=invite.pk).update(student=None)
        for number in range(2):  # two rounds are still one friend
            Round.objects.create(player=friend, course=self.course, kind='practice', day=self.today, right=number, finished_at=timezone.now())
        self.assertEqual(awards.of(player)['centre'][3]['have'], 1)
        for name in ('home', 'badges'):
            page = self.client.get(reverse(f'portal:{name}'))
            self.assertContains(page, found['account'])
            self.assertContains(page, 'data-badge="Bexato"')
            self.assertNotContains(page, 'data-badge="Olov"')  # not taken yet

    def test_friends_badge_has_four_big_stages(self):
        plan = awards.CENTRE[3]
        rows = [awards._row(plan, {'joined': number}) for number in (4, 5, 10, 20, 49, 50, 80)]
        self.assertEqual([(row['step'], row['title'], row['next'], row['full']) for row in rows], [(0, '', 'Bronza', False), (1, 'Bronza', 'Oltin', False),
            (2, 'Oltin', 'Olmos', False), (3, 'Olmos', 'Afsona', False), (3, 'Olmos', 'Afsona', False), (4, 'Afsona', 'Afsona', True), (4, 'Afsona', 'Afsona', True)])

    def test_rank_needs_time_and_every_kind_of_work(self):
        guest = Player.objects.create(name='Laylo')
        self.rounds(guest, 'practice', 5, each=300)  # one endless day
        self.assertEqual((awards.of(guest)['rank']['level'], awards.of(guest)['rank']['points']), (0, 40))
        self.rounds(guest, 'practice', 5, days=20, each=6)
        best = awards.of(guest)['best']  # the profile shows at most four, the highest stages first
        self.assertEqual((best[0]['name'], 'Toifa' in [row['name'] for row in best], len(best) <= awards.SHOWN), ('Bexato', True, True))
        self.assertEqual([row['level'] for row in best], sorted((row['level'] for row in best), reverse=True))
        found = awards.of(guest)['rank']
        self.assertEqual((found['level'], found['points']), (2, 800))
        self.assertEqual(found['ready'], 36)  # 800 of 2500 points and 20 of 50 days

        # A guest climbs to the fourth stage; the last two ask for lessons and coins.
        full = {'days': 400, 'right': 12000, 'games': 2000, 'quests': 400, 'lessons': 0, 'exams': 0, 'coins': 0, 'friends': 0}
        found = awards.rank(full, False)
        self.assertEqual((found['title'], found['closed'], found['ready']), ('Yoqut', True, 50))
        near = awards.rank({**full, 'lessons': 120, 'coins': 999}, True)
        self.assertEqual((near['title'], near['ready']), ('Olmos', 99))  # never 100 before the stage is taken
        top = awards.rank({**full, 'lessons': 120, 'coins': 1000}, True)
        self.assertEqual((top['title'], top['full'], top['ready']), ('Afsona', True, 100))
        self.assertEqual(awards.rank({**full, 'days': 299, 'lessons': 120, 'coins': 1000}, True)['title'], 'Olmos')  # points alone are not enough

    def test_answer_is_not_shown_before_choosing(self):
        self.questions()
        page = self.client.get(reverse('portal:quiz'))
        self.assertNotContains(page, 'is-right')
        self.assertNotContains(page, 'Izoh')

    def test_only_approved_questions_and_own_answers(self):
        self.questions(4)
        self.questions(9, level=2, status='draft')
        self.assertIsNone(practice.start(self.student))
        self.assertContains(self.client.get(reverse('portal:quiz')), 'tayyorlanmoqda')
        self.questions(5, level=3)
        quiz = practice.start(self.student)
        self.assertFalse(quiz.answers.exclude(question__status='approved').exists())
        row = quiz.answers.first()
        for student, choice in ((self.foreign, 2), (self.student, 7)):
            with self.assertRaises(ValidationError):
                practice.answer(student=student, answer_id=row.pk, choice=choice)
        self.assertEqual(self.client.post(reverse('portal:quiz'), {'answer': 'x', 'choice': '2'}).status_code, 400)

    def test_daily_questions_count_in_the_tasks_and_can_finish_them(self):
        self.questions()
        player, now, today = Player.objects.create(student=self.student, name='Imrona'), timezone.now(), practice.tashkent_today()
        for kind, right, xp in (('sprint', 10, 10), ('spell', 5, 3)):
            Round.objects.create(player=player, course=self.course, kind=kind, day=today, right=right, xp=xp, finished_at=now)
        quiz = practice.start(self.student)
        self.assertEqual([task['done'] for task in quests.today(player)['tasks']], [15, 2, 13])
        for row in quiz.answers.all():
            self.assertFalse(quests.today(player)['given'])
            practice.answer(student=self.student, answer_id=row.pk, choice=2)
        state = quests.today(player)
        self.assertEqual(([task['done'] for task in state['tasks']], state['given']), ([20, 2, 25], True))
        practice.answer(student=self.student, answer_id=row.pk, choice=2)
        self.assertEqual(Round.objects.filter(kind=quests.QUEST).count(), 1)
        self.assertEqual(practice.total_xp(self.student), 13 + 15 + quests.XP)
        other = Player.objects.create(name='Laylo')
        self.assertEqual([task['done'] for task in quests.today(other)['tasks']], [0, 0, 0])

    def test_two_subjects_take_turns(self):
        second = Course.objects.create(name='Tarix', monthly_price=1)
        group = Group.objects.create(course=second, name='Tarix 1', status='active', start_date=self.start,
            monthly_price=1, capacity=10)
        Enrollment.objects.create(group=group, student=self.student, join_date=self.start)
        Course.objects.create(name='Matematika', monthly_price=1)  # not this pupil's subject
        self.questions()
        self.questions(course=second)
        days = [self.play(self.today + timedelta(days=number)).course_id for number in range(4)]
        self.assertEqual(days[:2], days[2:])
        self.assertEqual(set(days), {self.course.pk, second.pk})
        self.assertFalse(QuizAnswer.objects.exclude(question__course_id__in=days).exists())

    def test_streak_bonus_gap_and_old_details(self):
        self.questions()
        for number in range(7):
            quiz = self.play(self.today + timedelta(days=number))
        self.assertEqual(quiz.xp, 5 * 2 + 5 + 50)
        with patch('portal.practice.tashkent_today', return_value=self.today + timedelta(days=7)):
            self.assertEqual(practice.streak(self.student)['current'], 7)  # today is still open
        with patch('portal.practice.tashkent_today', return_value=self.today + timedelta(days=8)):
            result = practice.streak(self.student)
            self.assertEqual((result['current'], result['best']), (0, 7))
        before = practice.total_xp(self.student)
        self.play(self.today + timedelta(days=practice.KEEP_DAYS + 20))
        self.assertEqual(QuizAnswer.objects.count(), 5)
        self.assertEqual(DailyQuiz.objects.count(), 8)
        self.assertGreater(practice.total_xp(self.student), before)

    def test_new_questions_first_and_levels_open(self):
        self.questions(10)
        self.questions(10, level=2)
        first, second = self.play(self.today), self.play(self.today + timedelta(days=1))
        used = set(first.answers.values_list('question', flat=True))
        self.assertFalse(used & set(second.answers.values_list('question', flat=True)))
        self.assertEqual(practice.level_in(self.student, self.course), 1)
        DailyQuiz.objects.filter(pk=first.pk).update(right=20)
        self.assertEqual(practice.level_in(self.student, self.course), 2)

    def test_staff_bank_scope_and_review(self):
        rows = self.questions(2, status='draft')
        other = Course.objects.create(name='Matematika', monthly_price=1)
        hidden = self.questions(1, course=other, status='draft')[0]
        self.assertEqual(self.client.get(reverse('portal:questions')).status_code, 302)  # a pupil is not staff
        self.login_as(self.teacher)
        page = self.client.get(reverse('portal:questions'))
        self.assertContains(page, rows[0].text)
        self.assertNotContains(page, 'Matematika')
        self.assertEqual(self.client.get(reverse('portal:question-edit', args=[hidden.pk])).status_code, 404)
        decide = reverse('portal:question-decide')
        self.assertEqual(self.client.post(decide, {'course': other.pk, 'ids': [hidden.pk], 'action': 'approve'}).status_code, 404)
        self.client.post(decide, {'course': self.course.pk, 'ids': [rows[0].pk, hidden.pk], 'action': 'approve'})
        rows[0].refresh_from_db()
        hidden.refresh_from_db()
        self.assertEqual((rows[0].status, rows[0].approved_by, hidden.status), ('approved', self.teacher, 'draft'))
        self.assertEqual(AuditEvent.objects.filter(action='question.approved').count(), 1)
        data = {'course': self.course.pk, 'grade': 1, 'text': 'To‘g‘ri yozilganini toping', 'answer': 1,
            'option_1': 'Toshkent', 'option_2': 'toshkent', 'option_3': 'Toshkend', 'option_4': 'Tashkent'}
        edit = reverse('portal:question-edit', args=[rows[0].pk])
        self.assertEqual(self.client.post(edit, {**data, 'option_2': 'Toshkent'}).status_code, 400)
        self.assertRedirects(self.client.post(edit, data), f"{reverse('portal:questions')}?course={self.course.pk}")
        rows[0].refresh_from_db()
        self.assertEqual((rows[0].status, rows[0].approved_by), ('approved', self.teacher))
        Question.objects.filter(pk=rows[0].pk).update(status='archived', approved_by=None)
        self.client.post(edit, data)
        rows[0].refresh_from_db()
        self.assertEqual(rows[0].status, 'archived')  # editing does not bring it back

    def test_management_only_reads_questions(self):
        Course.objects.create(name='Matematika', monthly_price=1)
        row = self.questions(1, status='draft')[0]
        self.login_as(self.admin)
        url = reverse('portal:questions')
        page = self.client.get(url, {'course': self.course.pk})
        self.assertContains(page, row.text)
        self.assertContains(page, 'Matematika')
        self.assertCountEqual(page.context['teachers'], [self.teacher, self.other])  # both teach this subject
        self.assertFalse(self.client.get(url, {'course': Course.objects.get(name='Matematika').pk}).context['teachers'])
        self.assertNotContains(page, reverse('portal:question-create'))
        self.assertNotContains(page, reverse('portal:question-decide'))
        self.assertEqual(self.client.get(reverse('portal:question-create')).status_code, 403)
        self.assertEqual(self.client.post(reverse('portal:question-edit', args=[row.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('portal:question-decide'),
            {'course': self.course.pk, 'ids': [row.pk], 'action': 'approve'}).status_code, 403)
        row.refresh_from_db()
        self.assertEqual(row.status, 'draft')

    def test_ready_banks(self):
        for path in BANK.glob('*.txt'):
            with self.subTest(path.stem):
                source = [line.split(' | ') for line in path.read_text(encoding='utf-8').splitlines() if line and line[0] != '#']
                rows = read_bank(path.read_text(encoding='utf-8').splitlines())
                self.assertTrue(all(sum(row['grade'] == grade for row in rows) >= 20 for grade in range(1, 6)))
                self.assertEqual(len({row['text'] for row in rows}), len(rows))
                for given, row in zip(source, rows, strict=True):
                    self.assertEqual(row[f"option_{row['answer']}"], given[2])
                    self.assertLessEqual(max(len(row['text']), len(row['explanation'])), 400)
                places = [sum(row['answer'] == place for row in rows) for place in (1, 2, 3, 4)]
                self.assertLessEqual(max(places) - min(places), 1)
        for expected in ('added=101 already_there=0', 'added=0 already_there=101'):
            out = StringIO()
            call_command('load_questions', 'tarix', course=self.course.name, stdout=out)
            self.assertIn(expected, out.getvalue())
        self.assertFalse(Question.objects.exclude(status='draft').exists())
