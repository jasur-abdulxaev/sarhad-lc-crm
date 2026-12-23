"""Small games (D55)."""
import json
from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Course

from . import battle, games, play, rating, words
from .models import Player, Question, Round
from .test_play import ANSWERS
from .tests import PortalMixin


class WordTests(TestCase):
    def test_every_pair_has_one_answer(self):
        for subject, groups in words.WORDS.items():
            found = words.pairs(subject)
            self.assertEqual(len(found), sum(text.count('=') for text in groups), subject)
            self.assertEqual(len({meaning for meaning, _ in found.values()}), len(found), subject)
            for step in range(1, 6):
                self.assertGreaterEqual(sum(row[1] == step for row in found.values()), 12)
            self.assertLessEqual(max(len(text) for word, row in found.items() for text in (word, row[0])), 20)


@override_settings(SECURE_SSL_REDIRECT=False)
class GameTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.english = Course.objects.filter(name='Ingliz tili').first() or Course.objects.create(name='Ingliz tili', monthly_price=1)
        rows = []
        for number in range(40):
            row = Question(course=self.english, text=f'Savol {number}', option_1='a', option_2='b', option_3='c', option_4='d', answer=2,
                status='approved', approved_by=self.teacher)
            row.set_grade(1 + number % 5)
            rows.append(row)
        Question.objects.bulk_create(rows)
        self.player = Player.objects.create(name='Laylo', phone='+998 90 123 45 67', age=3, gender='f')

    def sprint(self, right, wrong=3):
        row = games.start(self.player, self.english, 'sprint')
        for number in range(right + wrong):
            row, _ = games.answer(self.player, row.pk, number, 2 if number < right else 1)
        return row

    def pair(self, row, word):
        meaning = words.pairs('Ingliz tili')[row.questions['left'][word]][0]
        return row.questions['right'].index(meaning)

    def test_sprint_ends_at_three_mistakes_and_costs_no_lives(self):
        row = self.sprint(7)
        self.assertEqual((row.right, row.xp, row.finished_at is not None), (7, 7, True))
        self.assertEqual(games.answer(self.player, row.pk, 10, 2), (row, False))
        self.player.refresh_from_db()
        self.assertEqual(play.hearts(self.player)['count'], 5)
        self.assertEqual((len(games.review(row)), games.record(self.player, 'sprint')), (3, 7))

    def test_repeated_tap_counts_once_and_order_is_kept(self):
        row = games.start(self.player, self.english, 'sprint')
        for _ in range(2):
            row, right = games.answer(self.player, row.pk, 0, 2)
            self.assertTrue(right)
        self.assertEqual(row.right, 1)
        for bad in ((5, 2), (1, 9)):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, *bad)
        self.assertEqual(games.start(self.player, self.english, 'sprint').pk, row.pk)

    def test_server_keeps_the_clock(self):
        row = games.start(self.player, self.english, 'sprint')
        games.answer(self.player, row.pk, 0, 2)
        self.assertIsNone(games.finish(self.player, row.pk).finished_at)  # too early to close
        with patch('portal.games.timezone.now', return_value=timezone.now() + timedelta(seconds=70)):
            row, right = games.answer(self.player, row.pk, 1, 2)
            self.assertEqual((right, row.right, row.xp, games.seconds(row)), (False, 1, 1, 60))
            self.assertNotEqual(games.start(self.player, self.english, 'sprint').pk, row.pk)

    def test_forgotten_game_is_closed_by_the_next_one(self):
        old = games.start(self.player, self.english, 'match')
        games.answer(self.player, old.pk, 0, self.pair(old, 0))
        Round.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(hours=1))
        games.start(self.player, self.english, 'match')
        old.refresh_from_db()
        self.assertEqual((old.right, old.xp, old.finished_at is not None), (1, 1, True))

    def test_match_gives_xp_only_for_the_first_try(self):
        row = games.start(self.player, self.english, 'match')
        self.assertEqual(sorted(row.questions['right']), sorted(words.pairs('Ingliz tili')[word][0] for word in row.questions['left']))
        first = self.pair(row, 0)
        self.assertFalse(games.answer(self.player, row.pk, 0, (first + 1) % 5)[1])
        for word in range(games.WORDS):
            for _ in range(2):
                row, right = games.answer(self.player, row.pk, word, self.pair(row, word))
        self.assertEqual((row.right, row.xp, row.finished_at is not None), (9, 9, True))
        self.assertEqual([word for word, _ in games.review(row)], [row.questions['left'][0]])
        other = games.start(self.player, self.english, 'match')
        with self.assertRaises(ValidationError):
            games.answer(self.player, other.pk, 0, 7)  # a word of the other board

    def test_daily_limits_and_every_rating(self):
        battle.choose(self.player, number='5')
        for _ in range(5):
            self.sprint(9)
        self.assertEqual(play.total_xp(self.player), games.XP_DAY)
        self.player.refresh_from_db()
        self.assertEqual(rating.overall(self.player)['mine']['score'], games.XP_DAY)
        self.assertEqual(battle.table(self.player.school)['mine']['score'], games.XP_DAY)
        self.assertEqual(play.streak(self.player)['current'], 1)
        Round.objects.create(player=self.player, course=self.english, kind='practice', day=play.tashkent_today(), xp=68, finished_at=timezone.now())
        Round.objects.filter(kind='sprint').update(xp=0)
        Round.objects.filter(kind='practice').update(xp=95)
        self.assertEqual(self.sprint(9).xp, 5)

    def test_games_do_not_disturb_practice(self):
        self.sprint(3)
        games.start(self.player, self.english, 'match')
        row = play.start(self.player, self.english, 'practice')
        self.assertEqual(len(row.questions), play.SIZE)
        self.assertTrue(play.start(self.player, self.english, 'level').questions)

    def test_only_language_subjects_have_words(self):
        self.assertEqual([row.name for row in games.subjects('match')], ['Ingliz tili'])
        Course.objects.filter(pk=self.english.pk).update(name='Kimyo')
        self.assertEqual(games.subjects('match'), [])
        with self.assertRaises(ValidationError):
            games.start(self.player, Course.objects.get(pk=self.english.pk), 'match')

    def test_in_the_browser(self):
        page = self.client.get(reverse('portal:games'))  # open before the first launch
        self.assertContains(page, reverse('portal:join') + '?to=games')
        self.assertRedirects(self.client.post(reverse('portal:game-begin', args=[self.english.pk, 'sprint'])), reverse('portal:join'))
        self.assertContains(self.client.get(reverse('portal:join') + '?to=games'), 'name="to"')
        self.assertRedirects(self.client.post(reverse('portal:join'), {**ANSWERS, 'to': 'games'}), reverse('portal:games'))
        self.assertContains(self.client.get(reverse('portal:games')), 'So‘z juftlash')
        page = self.client.post(reverse('portal:game-begin', args=[self.english.pk, 'sprint']), follow=True)
        path = page.request['PATH_INFO']
        self.assertEqual(set(page.context['data']['questions'][0]), {'text', 'options'})  # no answers in the page

        def post(**body):
            return self.client.post(path + 'answer/', json.dumps(body), 'application/json')

        def send(first, second):
            return post(first=first, second=second)

        self.assertEqual(send(0, 2).json(), {'right': True, 'over': False, 'score': 1})
        self.assertEqual([send(*bad).status_code for bad in (('0', 2), (True, 2), (9, 2), (None, None))], [400] * 4)
        self.assertEqual(self.client.post(path + 'answer/', '[]', 'application/json').status_code, 400)
        for number in (1, 2, 3):
            last = send(number, 1).json()
        self.assertTrue(last['over'])
        self.assertEqual(post(stop=True).json(), {'right': False, 'over': True, 'score': 1})
        self.assertContains(self.client.get(path), 'Eslab qoling')
        self.assertEqual(self.client.get(path.replace('/game/', '/round/')).status_code, 404)
        self.assertEqual(self.client.post(reverse('portal:game-begin', args=[self.english.pk, 'duel'])).status_code, 404)
        self.client.cookies.clear()
        self.client.post(reverse('portal:join'), {**ANSWERS, 'name': 'Islom'})
        self.assertEqual((self.client.get(path).status_code, send(0, 2).status_code), (404, 404))
