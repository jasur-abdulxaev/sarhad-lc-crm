"""Small games (D55), their rating, the tasks of the day and half lives (D56)."""
import json
import re
import uuid
from datetime import date, timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Course

from . import battle, games, howto, play, puzzles, quests, rating, sentences, words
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


class PuzzleTests(TestCase):
    def test_target_numbers_have_a_solution(self):
        for step in range(1, 6):
            for _ in range(200):
                numbers, goal, text = puzzles.target(step)
                self.assertEqual(eval(text.replace('−', '-').replace('×', '*').replace(':', '/')), goal, text)  # noqa: S307 - made by us
                self.assertEqual(sorted(re.findall(r'\d+', text), key=int), [str(number) for number in sorted(numbers)])
        self.assertTrue(puzzles.solves([8, 3, 4], 20, [[0, '×', 1], [3, '−', 2]]))
        for bad in ([[0, '×', 1]], [[0, '×', 0], [3, '−', 2]], [[0, '×', 1], [0, '−', 2]], [[2, '−', 0], [3, '+', 1]], [[0, ':', 1], [3, '+', 2]]):
            self.assertFalse(puzzles.solves([8, 3, 4], 20, bad), bad)

    def test_lines_have_one_order(self):
        texts = [text for _, _, text in puzzles.events()]
        self.assertEqual(len(set(texts)), len(texts))
        for _ in range(50):
            made = puzzles.lines()
            self.assertEqual([len({year for _, year in line}) for line in made], [4] * 10)

    def test_no_word_fits_two_groups_of_one_board(self):
        values = {'²': '**2', '³': '**3', '⁴': '**4', '⁶': '**6', '⁰': '**0', '¹': '**1', '−': '-', '×': '*', ':': '/', ',': '.', '%': '/100'}
        for subject in puzzles.GROUPS:
            for rows in puzzles.groups(subject):
                words_here = [(tag, word) for tag, _, group in rows for word in group]
                self.assertEqual(len({word for _, word in words_here}), len(words_here), subject)
                self.assertGreaterEqual(len({tag for tag, *_ in rows}), 8)
                for _, name, group in rows:
                    self.assertGreaterEqual(len(group), 4, name)
                    self.assertLessEqual(max(map(len, group)), 26)
                    if re.fullmatch(r'[0-9/]+ ga teng', name):
                        value = name.removesuffix(' ga teng')
                        for word in [value, *group]:
                            text = re.sub(r'√(\d+)', r'\1**0.5', word)
                            for sign, code in values.items():
                                text = text.replace(sign, code)
                            self.assertAlmostEqual(eval(text), eval(value), msg=word)  # noqa: S307 - written by us
            for board in puzzles.boards(subject):
                self.assertEqual((len(board['tiles']), sorted(sum((places for _, places in board['groups']), []))), (16, list(range(16))))


class SentenceTests(TestCase):
    def test_every_line_is_whole(self):
        for subject, text in sentences.ERRORS.items():
            rows = [line.split('|') for line in text.split('\n') if line]
            self.assertEqual([sum(row[0] == step for row in rows) for step in '12345'], [5] * 5, subject)
            for _, line in rows:
                found, place, mend = sentences._mend(line)
                self.assertNotEqual(found[place].rstrip('.,?'), mend, line)
                self.assertEqual((line.count('['), ' ' in line.split('[')[1].split('>')[0]), (1, False), line)
        for subject, text in sentences.SENTENCES.items():
            rows = [line.split('|') for line in text.split('\n') if line]
            self.assertEqual([sum(row[0] == step for row in rows) for step in '12345'], [4] * 5, subject)
            for row in rows:
                self.assertEqual(len(row), 2 if subject == 'Ona tili' else 3, row)
                for order in row[1].split(' / '):
                    self.assertTrue(3 <= len(order.split()) <= 10 and max(map(len, order.split())) <= 14, row)

    def test_words_of_the_day(self):
        for subject in sentences.DAILY:
            rows = sentences.daily(subject)
            self.assertEqual(len({word for word, _ in rows}), len(rows))
            for word, meaning in rows:
                self.assertTrue(len(word) == sentences.LETTERS and set(word) <= set(''.join(sentences.KEYS[subject])) and meaning, word)
            first = date.fromordinal(len(rows) * 7000)
            self.assertEqual(len({sentences.word_of(subject, first + timedelta(days=number))[0] for number in range(len(rows))}), len(rows))
        self.assertEqual([sentences.marks(*pair) for pair in (('apple', 'apple'), ('sheep', 'speed'), ('llama', 'hello'), ('eerie', 'green'))],
            ['ggggg', 'gxggy', 'yyxxx', 'yyyxx'])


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
            row, *_ = games.answer(self.player, row.pk, number, 2 if number < right else 1)
        return row

    def pair(self, row, word):
        meaning = words.pairs('Ingliz tili')[row.questions['left'][word]][0]
        return row.questions['right'].index(meaning)

    def test_sprint_ends_at_three_mistakes_and_takes_half_a_life(self):
        row = self.sprint(7)
        self.assertEqual((row.right, row.xp, row.finished_at is not None), (7, 7, True))
        self.assertEqual(games.answer(self.player, row.pk, 10, 2), (row, False, None))
        self.player.refresh_from_db()
        self.assertEqual(play.hearts(self.player)['count'], 9)
        self.assertEqual(len(games.review(row)), 3)

    def test_repeated_tap_counts_once_and_order_is_kept(self):
        row = games.start(self.player, self.english, 'sprint')
        for _ in range(2):
            row, right, _ = games.answer(self.player, row.pk, 0, 2)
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
            row, right, _ = games.answer(self.player, row.pk, 1, 2)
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
                row, *_ = games.answer(self.player, row.pk, word, self.pair(row, word))
        self.assertEqual((row.right, row.xp, row.finished_at is not None), (9, 9, True))
        self.assertEqual([word for word, _ in games.review(row)], [row.questions['left'][0]])
        other = games.start(self.player, self.english, 'match')
        with self.assertRaises(ValidationError):
            games.answer(self.player, other.pk, 0, 7)  # a word of the other board

    def test_daily_limits_and_every_rating(self):
        battle.choose(self.player, number='5')
        for _ in range(6):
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
        begin = reverse('portal:game-begin', args=[self.english.pk, 'sprint'])
        page = self.client.post(begin, follow=True)  # the first time it is explained, and no game has started yet
        self.assertEqual(page.redirect_chain, [(reverse('portal:game-how', args=[self.english.pk, 'sprint']), 302)])
        self.assertContains(page, 'name="ready"')
        self.assertFalse(Round.objects.exclude(player=self.player).exists())
        page = self.client.post(begin, {'ready': '1'}, follow=True)
        path = page.request['PATH_INFO']
        self.assertEqual(set(page.context['data']['items'][0]), {'text', 'options'})  # no answers in the page

        def post(**body):
            return self.client.post(path + 'answer/', json.dumps(body), 'application/json')

        def send(first, second):
            return post(first=first, second=second)

        self.assertEqual(send(0, 2).json(), {'right': True, 'over': False, 'score': 1, 'correct': 2})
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

    def solve(self, kind, course=None, right=None):
        """Play one game to the end; the first `right` answers are correct (all when None)."""
        row = games.start(self.player, course or self.english, kind)
        for place in range(len(row.questions)):
            good = games._answer_of(row, place)
            bad = '' if kind == 'spell' else good % (2 if kind == 'truth' else 4) + 1
            row, *_ = games.answer(self.player, row.pk, place, good if right is None or place < right else bad)
            if row.finished_at:
                break
        return row

    def maths(self):
        course = Course.objects.filter(name='Matematika').first() or Course.objects.create(name='Matematika', monthly_price=1)
        for row in Question.objects.filter(course=self.english)[:10]:
            copy = Question(course=course, text=row.text, option_1='a', option_2='b', option_3='c', option_4='d', answer=2, status='approved',
                approved_by=self.teacher)
            copy.set_grade(1)
            copy.save()
        return course

    def test_sums_are_right_and_have_one_answer(self):
        signs = {'−': '-', '×': '*', ':': '/'}
        for step in range(1, 6):
            for _ in range(200):
                text, answer = games._sum(step)
                if 'foizi' in text:
                    whole, part = text.replace(' foizi', '').split(' ning ')
                    text = f'{whole} * {part} / 100'
                for sign, code in signs.items():
                    text = text.replace(sign, code)
                self.assertRegex(text, r'^[0-9+*/() -]+$')
                self.assertEqual(eval(text), answer, text)  # noqa: S307 - checked just above
        for _, options, place in games._math(None):
            self.assertEqual((len(set(options)), place in (1, 2, 3, 4)), (4, True))

    def test_new_games_from_start_to_end(self):
        row = self.solve('math', self.maths(), right=9)
        self.assertEqual((row.right, row.xp, len(games.review(row))), (9, 5, 3))
        row = self.solve('truth', right=4)
        self.assertEqual((row.right, row.xp, len(games.review(row))), (4, 2, 3))
        row = self.solve('spell', right=8)
        self.assertEqual((row.right, row.xp, len(games.review(row))), (8, 8, 2))
        for word, letters in row.questions:
            self.assertEqual((sorted(word), word != letters), (sorted(letters), True))
        for subject in words.WORDS:
            found = games._spellable(subject)
            self.assertGreaterEqual(min(sum(item[1] == step for item in found.values()) for step in range(1, 6)), 2, subject)

    def test_target_and_order_from_start_to_end(self):
        maths = self.maths()
        row = games.start(self.player, maths, 'target')
        Round.objects.filter(pk=row.pk).update(questions=[[[8, 3, 4], 20, '(8 × 3) − 4']] * 10)
        for bad in (None, 5, [[0, '×', 1]], [[0, '^', 1], [3, '−', 2]], [['0', '×', 1], [3, '−', 2]]):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, bad)
        for place in range(10):
            row, right, correct = games.answer(self.player, row.pk, place, [[0, '×', 1], [3, '−', 2]] if place < 8 else [])
            self.assertEqual(right, place < 8)
        self.assertEqual((row.right, row.xp, row.finished_at is not None, correct), (8, 16, True, '(8 × 3) − 4'))
        self.assertEqual(games.review(row)[0], ('8, 3, 4 → 20', '(8 × 3) − 4'))
        history = Course.objects.filter(name='Tarix').first() or Course.objects.create(name='Tarix', monthly_price=1)
        Question.objects.filter(course=maths).update(course=history)
        row = games.start(self.player, history, 'order')
        self.assertEqual(set(games.shown(row)['items'][0]), {'events'})
        for bad in ([0, 1, 2], [0, 1, 2, 2], [0, 1, 2, 4], 'abcd', [True, 0, 2, 3]):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, bad)
        for place in range(5):
            good = games._answer_of(row, place)['order']
            row, right, correct = games.answer(self.player, row.pk, place, good if place < 2 else good[::-1])
            self.assertEqual((right, len(correct['years'])), (place < 2, 4))
        self.assertEqual((row.right, row.xp, row.finished_at is not None), (2, 4, True))
        self.assertEqual(self.client.get(reverse('portal:games')).status_code, 200)

    def level(self, kind, level, course=None, wrong=0):
        """Play one level; the first `wrong` places are answered badly."""
        row = games.start(self.player, course or self.english, kind, level)
        if kind == 'match':
            for word in range(len(row.questions['left'])):
                row, *_ = games.answer(self.player, row.pk, word, self.pair(row, word))
        elif kind == 'groups':
            for number, board in enumerate(row.questions):
                for _, places in board['groups']:
                    row, *_ = games.answer(self.player, row.pk, number, places)
        else:
            for place, item in enumerate(row.questions):
                good = games._answer_of(row, place)
                bad = {'spell': '', 'build': [], 'target': []}.get(kind)
                if kind == 'build':
                    left, good = list(item[0]), []
                    for word in item[1].split():
                        good.append(left.index(word))
                        left[good[-1]] = None
                elif kind == 'order':
                    good, bad = good['order'], good['order'][::-1]
                elif kind == 'target':
                    continue  # its solution is a text; the judge has a test of its own
                elif bad is None:
                    bad = (good + 1) % 2 if kind == 'find' else good % (2 if kind == 'truth' else 4) + 1
                row, *_ = games.answer(self.player, row.pk, place, bad if place < wrong else good)
                if row.finished_at:
                    break
        return row

    def test_levels_open_one_after_another_and_give_stars(self):
        self.assertEqual([self.level('sprint', 1, wrong=wrong).stars for wrong in (3, 2, 1, 0)], [0, 1, 2, 3])
        self.assertEqual((games.passed(self.player, self.english), games.top_level(self.player, self.english, 'sprint')), ({('sprint', 1): 3}, 2))
        with self.assertRaises(ValidationError) as caught:
            games.start(self.player, self.english, 'sprint', 3)
        self.assertEqual(caught.exception.code, 'level')
        for bad in (0, 6):
            with self.assertRaises(ValidationError):
                games.start(self.player, self.english, 'sprint', bad or 9)
        self.level('sprint', 1, wrong=2)  # a worse result keeps the best stars
        self.assertEqual(games.passed(self.player, self.english), {('sprint', 1): 3})
        self.assertEqual(games.best_of_week(), {})  # levels are not in the rating
        late = games.start(self.player, self.english, 'sprint', 2)
        games.answer(self.player, late.pk, 0, 2)
        self.assertNotEqual(games.start(self.player, self.english, 'sprint').pk, late.pk)  # the contest closes the open level
        late.refresh_from_db()
        self.assertEqual((late.stars, late.right), (0, 1))
        Round.objects.create(player=self.player, course=self.english, kind='level', day=play.tashkent_today(), grade=4, finished_at=timezone.now())
        self.assertEqual(games.top_level(self.player, self.english, 'match'), 4)

    def test_every_game_has_five_levels(self):
        self.player = Player.objects.create(name='O‘quvchi', student=self.student)  # lives do not end
        maths = self.maths()
        history = Course.objects.filter(name='Tarix').first() or Course.objects.create(name='Tarix', monthly_price=1)
        turkish = Course.objects.filter(name='Turk tili').first() or Course.objects.create(name='Turk tili', monthly_price=1)
        for course in (history, turkish):
            for old in Question.objects.filter(course=maths):
                old.pk, old.course = None, course
                old._state.adding = True
                old.id = uuid.uuid4()
                old.save()
        for course in (maths, history, turkish, self.english):
            for kind in games.NAMES:
                if kind == 'word' or course not in games.subjects(kind) or kind == 'match' and course == turkish:
                    continue
                for number in games.LEVELS:
                    with self.subTest(kind=kind, course=course.name, level=number):
                        Round.objects.create(player=self.player, course=course, kind='level', day=play.tashkent_today(), grade=5,
                            finished_at=timezone.now())
                        row = self.level(kind, number, course)
                        size = len(row.questions['left']) if kind == 'match' else len(row.questions)
                        self.assertGreaterEqual(size, 1 if kind == 'groups' else 4)
                        if kind != 'target':
                            self.assertEqual((row.stars, row.finished_at is not None), (3, True))

    def test_level_pages(self):
        self.assertEqual(self.client.get(reverse('portal:game-levels', args=[self.english.pk, 'sprint'])).status_code, 302)
        self.client.post(reverse('portal:join'), ANSWERS)
        self.player = Player.objects.exclude(pk=self.player.pk).get()
        path, begin = (reverse(f'portal:{name}', args=[self.english.pk, 'sprint']) for name in ('game-levels', 'game-begin'))
        page = self.client.get(path)
        self.assertContains(page, 'name="level"', count=1)
        self.assertRedirects(self.client.post(begin, {'level': '4'}), path)
        row = self.level('sprint', 1, wrong=1)
        page = self.client.get(reverse('portal:game', args=[row.pk]))
        self.assertContains(page, 'Keyingi level')
        self.assertContains(page, 'Level o‘tildi!')
        self.assertContains(self.client.get(path), 'name="level"', count=2)
        self.assertContains(self.client.get(reverse('portal:games')), '2/15')
        self.assertContains(self.client.post(begin, {'level': '2'}, follow=True), '2-level')
        for kind in ('word', 'bad', 'order'):
            self.assertEqual(self.client.get(reverse('portal:game-levels', args=[self.english.pk, kind])).status_code, 404)

    def test_every_game_is_explained(self):
        self.client.post(reverse('portal:join'), ANSWERS)
        player, maths = Player.objects.exclude(pk=self.player.pk).get(), self.maths()
        for kind in games.NAMES:
            told = howto.how(kind, self.english)
            self.assertEqual((len(told['steps']), {tile['state'] for tile in told['tiles']} <= {'ok', 'bad', 'near', ''}), (3, True), kind)
            for course in (self.english, maths):
                page = self.client.get(reverse('portal:game-how', args=[course.pk, kind]) + '?level=1')
                self.assertEqual(page.status_code, 200 if course in games.subjects(kind) else 404)
        self.assertNotEqual(howto.how('groups', maths), howto.how('groups', self.english))
        begin = reverse('portal:game-begin', args=[self.english.pk, 'groups'])
        self.assertTrue(self.client.post(begin, {'level': '1'}).url.endswith('/how/?level=1'))
        for course, known in ((maths, False), (self.english, True)):  # sums in groups are a game of their own
            Round.objects.create(player=player, course=course, kind='groups', day=play.tashkent_today(), right=1, finished_at=timezone.now())
            self.assertEqual(games.known(player, self.english, 'groups'), known)
        self.assertIn('/game/', self.client.post(begin, {'level': '1'}).url)

    def test_the_page_names_the_group_on_easy_boards(self):
        maths, self.player = self.maths(), Player.objects.create(name='O‘quvchi', student=self.student)
        Round.objects.create(player=self.player, course=self.english, kind='level', day=play.tashkent_today(), grade=5, finished_at=timezone.now())
        Round.objects.create(player=self.player, course=maths, kind='level', day=play.tashkent_today(), grade=5, finished_at=timezone.now())
        for level in games.LEVELS:
            for course, named in ((self.english, level <= 3), (maths, True)):
                asks = games.shown(games.start(self.player, course, 'groups', level))['asks']
                self.assertEqual([bool(ask) for ask in asks], [named] * len(asks))
            signs = games.shown(games.start(self.player, maths, 'target', level))['items'][0]['signs']
            self.assertEqual(''.join(signs), puzzles.TARGETS[level - 1][2])

    def test_another_right_order_of_a_sentence(self):
        for subject, text in sentences.SENTENCES.items():
            for line in filter(None, text.split('\n')):
                first, *others = line.split('|')[1].split(' / ')
                for other in others:
                    self.assertEqual(sorted(other.casefold().split()), sorted(first.casefold().split()), other)
                    self.assertTrue(sentences.fits(subject, first, other.split()), other)
        row = games.start(self.player, self.english, 'build')
        item = ['rains home we If at it stay will'.split(), 'If it rains we will stay at home', '']
        row.questions[0] = row.questions[1] = item
        row.save(update_fields=['questions'])
        for place, order, right in ((0, 'we will stay at home If it rains', 1), (1, 'we will stay If it rains at home', 0)):
            row, *_ = games.answer(self.player, row.pk, place, [item[0].index(word) for word in order.split()])
            self.assertEqual(row.answers[place][1], right)
        self.assertEqual(row.right, 1)

    def test_find_and_build_from_start_to_end(self):
        row = games.start(self.player, self.english, 'find')
        self.assertEqual(set(games.shown(row)['items'][0]), {'words'})
        for bad in (-1, 99, True, 'a', None):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, bad)
        for place, (found, wrong, mend) in enumerate(row.questions[:5]):
            row, right, told = games.answer(self.player, row.pk, place, wrong if place < 2 else (wrong + 1) % len(found))
            self.assertEqual((right, told), (place < 2, {'place': wrong, 'mend': mend}))
        self.assertEqual((row.right, row.xp, row.finished_at is not None, len(games.review(row))), (2, 2, True, 3))
        row = games.start(self.player, self.english, 'build')
        self.assertEqual(set(games.shown(row)['items'][0]), {'mixed', 'text'})
        for bad in ([0], [0, 0, 1], 'abc', None):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, bad)
        for place, (mixed, sentence, _) in enumerate(row.questions):
            left, order = list(mixed), []
            for word in sentence.split():
                order.append(left.index(word))
                left[order[-1]] = None
            row, right, told = games.answer(self.player, row.pk, place, order if place < 9 else [])
            self.assertEqual((right, told), (place < 9, sentence))
        self.assertEqual((row.right, row.xp, row.finished_at is not None, len(games.review(row))), (9, 18, True, 1))

    def test_word_of_the_day_is_free_and_once_a_day(self):
        Player.objects.filter(pk=self.player.pk).update(lives=0, lives_at=timezone.now())
        row = games.start(self.player, self.english, 'word')
        word, meaning = row.questions[0]
        self.assertNotIn(word, json.dumps(games.shown(row)))
        for bad in ('abc', 'ab1de', 5, None, 'абвгд'):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, bad)
        for place in range(4):
            for _ in range(2):  # a repeated tap is one try
                row, right, told = games.answer(self.player, row.pk, place, 'zzzzz')
                self.assertEqual((right, len(row.answers), told['hint']), (False, place + 1, meaning if place >= 2 else None))
        row, right, told = games.answer(self.player, row.pk, 4, word)
        self.assertEqual((right, told['marks'], row.right, row.xp, row.finished_at is not None), (True, 'ggggg', 2, 4, True))
        self.assertEqual(games.start(self.player, self.english, 'word').pk, row.pk)
        with patch('portal.games.tashkent_today', return_value=play.tashkent_today() + timedelta(days=1)):
            self.assertNotEqual(games.start(self.player, self.english, 'word').questions, row.questions)
        self.client.post(reverse('portal:join'), ANSWERS)
        page = self.client.post(reverse('portal:game-begin', args=[self.english.pk, 'word']), {'ready': '1'}, follow=True)
        self.assertEqual((page.status_code, page.context['data']['size'], page.context['data']['tries']), (200, 5, 6))
        self.player = Player.objects.exclude(pk=self.player.pk).get()
        for place in range(6):
            row, *_ = games.answer(self.player, page.context['row'].pk, place, 'zzzzz')
        page = self.client.get(reverse('portal:game', args=[row.pk]))
        self.assertContains(page, 'Topilmadi')
        self.assertContains(page, word)
        self.assertNotContains(page, 'Yana o‘ynash')

    def test_groups_from_start_to_end(self):
        row = games.start(self.player, self.english, 'groups')
        self.assertEqual(set(games.shown(row)), {'boards', 'done', 'asks'})
        self.assertEqual(games.shown(row)['asks'], [[name for name, _ in row.questions[0]['groups']], None])
        self.assertNotIn(row.questions[1]['groups'][0][0], json.dumps(games.shown(row), ensure_ascii=False))
        first, second = (row.questions[0]['groups'][number][1] for number in (0, 1))
        close = first[:3] + second[:1]
        for _ in range(2):  # the same four again is not a second mistake
            row, right, told = games.answer(self.player, row.pk, 0, close)
            self.assertEqual((right, told, games.mistakes(row)), (False, {'name': None, 'near': True}, 1))
        for bad in ((1, first), (0, first[:3]), (0, [0, 1, 2, 16]), (9, first), (0, 'abcd')):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, *bad)
        for number, board in enumerate(row.questions):
            for name, places in board['groups']:
                for _ in range(2):
                    row, right, told = games.answer(self.player, row.pk, number, places[::-1])
                    self.assertTrue(right or row.finished_at)
        self.assertEqual((row.right, row.xp, row.finished_at is not None, games.review(row)), (8, 16, True, []))
        row = games.start(self.player, self.english, 'groups')
        parts = [places for _, places in row.questions[0]['groups']]
        for number in range(4):
            row, *_ = games.answer(self.player, row.pk, 0, [part[number] for part in parts])
        self.assertEqual((row.right, row.finished_at is not None, len(games.review(row))), (0, True, 4))

    def test_pages_do_not_tell_the_answer(self):
        course = self.maths()
        for kind, keys in (('math', {'text', 'options'}), ('truth', {'text', 'claim'}), ('spell', {'text', 'letters'})):
            row = games.start(self.player, course if kind == 'math' else self.english, kind)
            data = games.shown(row)
            self.assertEqual((set(data), set(data['items'][0])), ({'items', 'position'}, keys))
        for given in (True, None, 5, 'x' * 21, ['a']):
            with self.assertRaises(ValidationError):
                games.answer(self.player, row.pk, 0, given)

    def test_games_stop_for_a_guest_and_lead_to_the_trial(self):
        self.client.post(reverse('portal:join'), ANSWERS)
        self.player = Player.objects.exclude(pk=self.player.pk).get()
        for _ in range(play.HALVES):
            row = self.sprint(0)
        self.player.refresh_from_db()
        self.assertEqual(play.hearts(self.player)['count'], 0)
        page = self.client.get(reverse('portal:game', args=[row.pk]))
        self.assertContains(page, 'Cheksiz davom etish')
        self.assertNotContains(page, 'Yana o‘ynash')
        page = self.client.post(reverse('portal:game-begin', args=[self.english.pk, 'sprint']), follow=True)
        self.assertEqual(page.redirect_chain[0][0], reverse('portal:premium'))
        self.assertContains(page, reverse('portal:trial', args=[self.english.pk]))
        self.assertContains(self.client.get(reverse('portal:home')), 'Cheksiz davom etish')

    def test_pupil_plays_without_a_limit(self):
        self.player = Player.objects.create(name='O‘quvchi', student=self.student)
        for _ in range(play.HALVES + 2):
            self.sprint(0)
        self.assertIsNone(play.hearts(self.player))

    def test_rating_of_games(self):
        rows = [self.player] + [Player.objects.create(name=name, phone='+998 90 000 00 00', age=3) for name in ('Islom Aliyev', 'Imrona')]
        for player, right in zip(rows, (5, 7, 3)):
            self.player = player
            row = self.sprint(right)
        self.player = rows[0]
        board = games.board(rows[0], 'sprint', self.english)
        self.assertEqual((board['mine']['rank'], board['mine']['score']), (2, 5))
        row = self.sprint(8)
        place = games.progress(rows[0], row)
        self.assertEqual((place['before'], place['rank'], place['passed'], place['record'], place['next']), (2, 1, 1, True, []))
        self.assertFalse(games.progress(rows[0], self.sprint(1))['record'])
        Player.objects.filter(pk=rows[1].pk).update(hidden_at=timezone.now())
        self.assertEqual(len(games.best_of_week(self.english, 'sprint')['sprint', self.english.pk]), 2)
        Round.objects.update(day=play.tashkent_today() - timedelta(days=7))
        self.assertEqual(games.best_of_week(), {})

    def test_rating_page_opens_for_everybody(self):
        self.client.post(reverse('portal:join'), ANSWERS)
        for query in ('', '&kind=match', '&kind=bad&id=bad', f'&kind=sprint&id={self.english.pk}'):
            self.assertEqual(self.client.get(reverse('portal:rating') + '?by=games' + query).status_code, 200, query)
        self.sprint(3)
        page = self.client.get(reverse('portal:rating') + f'?by=games&kind=sprint&id={self.english.pk}')
        self.assertContains(page, 'Hali o‘ynamadingiz')
        self.assertNotContains(page, 'tashqarida')
        self.sign_in()
        self.assertContains(self.client.get(reverse('portal:rating') + '?by=games'), 'O‘yinlar')
        self.assertContains(self.client.get(reverse('portal:home')), 'Bugungi vazifalar')
        self.assertContains(self.client.get(reverse('portal:games')), 'o‘yinlar cheksiz')

    def test_tasks_of_the_day_reward_once(self):
        self.sprint(12)
        self.assertEqual(quests.today(self.player)['done'], 0)
        self.solve('spell')
        now = quests.today(self.player)
        self.assertEqual((now['done'], now['given']), (2, False))
        self.sprint(6)
        now = quests.today(self.player)
        self.assertEqual((now['done'], now['given'], play.total_xp(self.player)), (3, True, 12 + 10 + 6 + quests.XP))
        self.player.refresh_from_db()
        self.assertEqual(play.hearts(self.player)['count'], play.HALVES)
        self.sprint(6)
        self.assertEqual(Round.objects.filter(kind=quests.QUEST).count(), 1)
