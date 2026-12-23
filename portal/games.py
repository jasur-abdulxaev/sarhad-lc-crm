"""Small games on time (D55): "60 soniya" and matching words with their meanings.

They need no lives, so somebody whose lives ran out still has something to do. A game is a Round, so its XP
counts in the open rating, the battle of schools and the streak like any other. The server keeps the clock and the answers.
"""
import random
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from academics.lessons import tashkent_today
from . import play
from .models import Question, Round
from .words import pairs

SPRINT, MATCH = 'sprint', 'match'
NAMES = {SPRINT: '60 soniya', MATCH: 'So‘z juftlash'}
SECONDS = {SPRINT: 60, MATCH: 90}
GRACE = 8  # opening the page and a slow connection must not eat the player's time
MISTAKES = 3  # the sprint ends here: tapping at random does not pay
QUESTIONS = 30
SHORT = 90  # long questions are for practice, not for a race
WORDS, BOARD = 10, 5
XP_DAY = 30  # games are the light part of the day; the rest of play.XP_DAY comes from practice


def subjects(kind):
    return [row for row in play.subjects() if kind == SPRINT or len(pairs(row.name)) >= WORDS]


def left(row):
    """Whole seconds the player still has; the first GRACE seconds are free."""
    passed = (timezone.now() - row.created_at).total_seconds()
    return max(0, min(SECONDS[row.kind], int(SECONDS[row.kind] + GRACE - passed)))


def _close(player, row):
    earned = Round.objects.filter(player=player, day=row.day)
    games = earned.filter(kind__in=NAMES).aggregate(total=Sum('xp'))['total'] or 0
    everything = earned.aggregate(total=Sum('xp'))['total'] or 0
    row.xp = max(min(row.right, XP_DAY - games, play.XP_DAY - everything), 0)
    row.finished_at = min(timezone.now(), row.created_at + timedelta(seconds=SECONDS[row.kind] + GRACE))
    row.save()
    return row


def _sprint(player, course):
    questions = Question.objects.filter(pk__in=play._pool(course))
    top = play.skill(player, course) + 1
    rows = [(row.step, str(row.pk)) for row in questions if row.step <= top and len(row.text) <= SHORT]
    if len(rows) < play.TEST_SIZE:
        rows = [(row.step, str(row.pk)) for row in questions]
    return [pk for _, pk in sorted(random.sample(rows, min(QUESTIONS, len(rows))))]


def _match(player, course):
    words, top = pairs(course.name), play.skill(player, course) + 1
    near = [word for word, (_, step) in words.items() if step <= top]
    chosen = sorted(random.sample(near, WORDS), key=lambda word: words[word][1])
    meanings = []
    for start in range(0, WORDS, BOARD):
        board = [words[word][0] for word in chosen[start:start + BOARD]]
        random.shuffle(board)
        meanings += board
    return {'left': chosen, 'right': meanings}


@transaction.atomic
def start(player, course, kind):
    player = play._lock(player)
    for row in Round.objects.filter(player=player, kind=kind, finished_at__isnull=True):
        if row.course_id == course.pk and left(row):
            return row
        _close(player, row)
    if course not in subjects(kind):
        raise ValidationError('Bu fan uchun o‘yin hali tayyor emas.')
    return Round.objects.create(player=player, course=course, kind=kind, day=tashkent_today(),
        questions=(_sprint if kind == SPRINT else _match)(player, course))


def _judge_sprint(row, position, choice):
    if position < len(row.answers):  # a repeated tap
        return row.answers[position][1]
    if position != len(row.answers) or choice not in (1, 2, 3, 4):
        raise ValidationError('Sahifani yangilang.')
    question = Question.objects.get(pk=row.questions[position])
    right = choice == question.answer
    row.answers.append([choice, right, question.step])
    row.right += right
    return right


def _judge_match(row, word, meaning):
    if not (0 <= word < WORDS and 0 <= meaning < WORDS and word // BOARD == meaning // BOARD):
        raise ValidationError('Sahifani yangilang.')
    tries = [item for item in row.answers if item[0] == word]
    if any(item[2] for item in tries):
        return True
    right = pairs(row.course.name).get(row.questions['left'][word], ('',))[0] == row.questions['right'][meaning]
    row.answers.append([word, meaning, right])
    row.right += right and not tries  # a pair found after a mistake gives no XP
    return right


@transaction.atomic
def answer(player, pk, first, second):
    """(row, right). Answers after the time are not counted."""
    player = play._lock(player)
    row = Round.objects.select_related('course').get(pk=pk, player=player, kind__in=NAMES)
    if row.finished_at:
        return row, False
    if not left(row):
        return _close(player, row), False
    right = (_judge_sprint if row.kind == SPRINT else _judge_match)(row, first, second)
    if row.kind == SPRINT:
        over = mistakes(row) >= MISTAKES or len(row.answers) == len(row.questions)
    else:
        over = sum(item[2] for item in row.answers) == WORDS
    if over:
        _close(player, row)
    else:
        row.save()
    return row, right


@transaction.atomic
def finish(player, pk, stop=False):
    """Close a game whose time is over, or one the player stops: ending early gains nothing."""
    player = play._lock(player)
    row = Round.objects.select_related('course').get(pk=pk, player=player, kind__in=NAMES)
    return row if row.finished_at or (left(row) and not stop) else _close(player, row)


def mistakes(row):
    return sum(not item[1 if row.kind == SPRINT else 2] for item in row.answers)


def seconds(row):
    return min(SECONDS[row.kind], round((row.finished_at - row.created_at).total_seconds()))


def record(player, kind, course=None):
    """Most right answers so far."""
    rows = Round.objects.filter(player=player, kind=kind, finished_at__isnull=False)
    if course:
        rows = rows.filter(course=course)
    return rows.order_by('-right').values_list('right', flat=True).first() or 0


def review(row):
    """What to remember from this game: (question, right answer)."""
    if row.kind == SPRINT:
        wrong = [pk for pk, item in zip(row.questions, row.answers) if not item[1]]
        found = {str(item.pk): item for item in Question.objects.filter(pk__in=wrong)}
        return [(found[pk].text, found[pk].options[found[pk].answer - 1][2]) for pk in wrong]
    words = pairs(row.course.name)
    done = {item[0] for item in row.answers if item[2]} - {item[0] for item in row.answers if not item[2]}
    return [(word, words[word][0]) for index, word in enumerate(row.questions['left']) if index not in done and word in words]
