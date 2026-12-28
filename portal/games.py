"""Small games on time (D55, D56, D80, D81).

One game takes half a life; for a Sarhad pupil games are free. A game is a Round, so its XP
counts in the open rating, the battle of schools and the streak like any other. The server keeps the clock and the answers.
Everybody gets the same climb from easy to hard: only then can results be compared in one rating.
"""
import random
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from academics.lessons import tashkent_today
from . import play, puzzles, quests, sentences
from .models import Question, Round
from .rating import OPEN_TOP, _shown, short_name
from .words import pairs

MATH, SPRINT, TRUTH, MATCH, SPELL = 'math', 'sprint', 'truth', 'match', 'spell'
TARGET, ORDER, GROUPS = 'target', 'order', 'groups'
WORD, FIND, BUILDING = 'word', 'find', 'build'
NAMES = {WORD: 'Kun so‘zi', GROUPS: 'To‘rt guruh', TARGET: 'Nishon son', ORDER: 'Vaqt chizig‘i', MATH: 'Tez hisob', SPRINT: '60 soniya', TRUTH: 'Rost yoki yolg‘on',
    FIND: 'Xatoni top', BUILDING: 'Gap tuzish', MATCH: 'So‘z juftlash', SPELL: 'So‘z yig‘ish'}
SECONDS = {MATH: 60, SPRINT: 60, TRUTH: 45, MATCH: 90, SPELL: 90, TARGET: 120, ORDER: 120, GROUPS: 180, FIND: 90, BUILDING: 120,
    WORD: 24 * 60 * 60}  # the word of the day has no clock
GRACE = 8  # opening the page and a slow connection must not eat the player's time
LIMITS = {MATH: 3, SPRINT: 3, TRUTH: 3, ORDER: 3, FIND: 3, BUILDING: 3, GROUPS: 4}  # so many mistakes end the game: tapping at random does not pay
HALF = (MATH, TRUTH)  # quick answers: two of them make 1 XP
DOUBLE = (TARGET, ORDER, GROUPS, BUILDING, WORD)  # these need thinking: 2 XP each
PER_STEP = 6  # questions of each of the five steps
SHORT = 90  # long questions are for practice, not for a race
WORDS, BOARD = 10, 5
SUMS = 60
MATH_SUBJECT, HISTORY = 'Matematika', 'Tarix'
MOST = {MATCH: WORDS, SPELL: WORDS, TARGET: 10, ORDER: 10, GROUPS: 8, FIND: 10, BUILDING: 10}  # everything found
XP_DAY = 50  # the rest of play.XP_DAY comes from practice


def _spellable(subject):
    return {word: row for word, row in pairs(subject).items() if word.isalpha() and 3 <= len(word) <= 9}


def subjects(kind, rows=None):
    rows = play.subjects() if rows is None else rows
    if kind in (MATH, TARGET):
        return [row for row in rows if row.name == MATH_SUBJECT]
    if kind == ORDER:
        return [row for row in rows if row.name == HISTORY]
    if kind == GROUPS:
        return [row for row in rows if row.name in puzzles.GROUPS]
    if kind in (FIND, BUILDING, WORD):
        known = {FIND: sentences.ERRORS, BUILDING: sentences.SENTENCES, WORD: sentences.DAILY}[kind]
        return [row for row in rows if row.name in known]
    if kind in (MATCH, SPELL):
        return [row for row in rows if pairs(row.name)]
    return list(rows)


def left(row):
    """Whole seconds the player still has; the first GRACE seconds are free."""
    passed = (timezone.now() - row.created_at).total_seconds()
    return max(0, min(SECONDS[row.kind], int(SECONDS[row.kind] + GRACE - passed)))


def _close(player, row):
    earned = Round.objects.filter(player=player, day=row.day)
    games = earned.filter(kind__in=NAMES).aggregate(total=Sum('xp'))['total'] or 0
    everything = earned.aggregate(total=Sum('xp'))['total'] or 0
    worth = (row.right + 1) // 2 if row.kind in HALF else row.right * 2 if row.kind in DOUBLE else row.right
    row.xp = max(min(worth, XP_DAY - games, play.XP_DAY - everything), 0)
    row.finished_at = min(timezone.now(), row.created_at + timedelta(seconds=SECONDS[row.kind] + GRACE))
    row.save()
    quests.reward(player, row.course)
    return row


def _climb(course):
    """Short questions, the same number from every step, easy ones first."""
    rows = list(Question.objects.filter(pk__in=play._pool(course)))
    short = [row for row in rows if len(row.text) <= SHORT]
    rows = short if len(short) >= play.TEST_SIZE else rows
    chosen = []
    for step in range(1, 6):
        same = [row for row in rows if row.step == step]
        chosen += random.sample(same, min(PER_STEP, len(same)))
    return chosen


def _sprint(course):
    return [str(row.pk) for row in _climb(course)]


def _truth(course):
    """[question, the option shown]: half of the statements are true."""
    rows = []
    for row in _climb(course):
        wrong = random.choice([number for number in (1, 2, 3, 4) if number != row.answer])
        rows.append([str(row.pk), row.answer if random.random() < 0.5 else wrong])
    return rows


def _sum(step):
    """(text, answer) of one exercise."""
    pick = random.randint
    if step == 1:
        a, b = pick(2, 9), pick(2, 9)
        return random.choice([(f'{a} + {b}', a + b), (f'{a + b} − {a}', b)])
    if step == 2:
        a, b = pick(11, 49), pick(11, 49)
        return random.choice([(f'{a} + {b}', a + b), (f'{a + b} − {b}', a), (f'{a % 8 + 2} × {b % 4 + 2}', (a % 8 + 2) * (b % 4 + 2))])
    if step == 3:
        a, b = pick(3, 9), pick(6, 9)
        return random.choice([(f'{a} × {b}', a * b), (f'{a * b} : {a}', b), (f'{a * 10 + b} + {b * 10 + a}', 11 * (a + b))])
    if step == 4:
        a, b = pick(12, 29), pick(3, 9)
        return random.choice([(f'{a} × {b}', a * b), (f'{a * b} : {b}', a), (f'{a} + {b} × {b}', a + b * b)])
    a, b = pick(11, 19), pick(2, 9) * 10
    return random.choice([(f'{a} × {a}', a * a), (f'{b * 10} ning {a // 2 * 10} foizi', b * (a // 2)), (f'({a} + {b}) × 4', (a + b) * 4)])


def _math(course):
    """[text, four options, place of the answer]."""
    rows = []
    for number in range(SUMS):
        text, answer = _sum(min(number // 6 + 1, 5))
        near = [answer + move for move in (-10, -2, -1, 1, 2, 10) if answer + move > 0]
        options = random.sample(near, 3) + [answer]
        random.shuffle(options)
        rows.append([text, options, options.index(answer) + 1])
    return rows


def _words(words):
    """Two words of every step, easy ones first."""
    chosen = []
    for step in range(1, 6):
        chosen += random.sample([word for word, row in words.items() if row[1] == step], WORDS // 5)
    return chosen


def _match(course):
    words = pairs(course.name)
    chosen, meanings = _words(words), []
    for start in range(0, WORDS, BOARD):
        board = [words[word][0] for word in chosen[start:start + BOARD]]
        random.shuffle(board)
        meanings += board
    return {'left': chosen, 'right': meanings}


def _spell(course):
    """[word, mixed letters]."""
    rows = []
    for word in _words(_spellable(course.name)):
        letters = list(word)
        while ''.join(letters) == word:
            random.shuffle(letters)
        rows.append([word, ''.join(letters)])
    return rows


BUILD = {MATH: _math, SPRINT: _sprint, TRUTH: _truth, MATCH: _match, SPELL: _spell, TARGET: lambda course: puzzles.targets(),
    ORDER: lambda course: puzzles.lines(), GROUPS: lambda course: puzzles.boards(course.name),
    FIND: lambda course: sentences.errors(course.name), BUILDING: lambda course: sentences.sentences(course.name),
    WORD: lambda course: [sentences.word_of(course.name, tashkent_today())]}


@transaction.atomic
def start(player, course, kind):
    player = play._lock(player)
    for row in Round.objects.filter(player=player, kind=kind, finished_at__isnull=True).select_related('course'):
        if row.course_id == course.pk and left(row) and (kind != WORD or row.day == tashkent_today()):
            return row
        _close(player, row)
    if course not in subjects(kind):
        raise ValidationError('Bu fan uchun o‘yin hali tayyor emas.')
    if kind == WORD:  # once a day, so it costs no life; coming back shows the result
        old = Round.objects.filter(player=player, course=course, kind=WORD, day=tashkent_today()).first()
        if old:
            return old
    hearts = play.hearts(player) if kind != WORD else None
    if hearts:
        if not hearts['count']:
            raise ValidationError('Jonlaringiz tugadi.', code='lives')
        play.spend(player)
    return Round.objects.create(player=player, course=course, kind=kind, day=tashkent_today(), questions=BUILD[kind](course))


def _answer_of(row, position):
    """What was right at this place, told only after the player has answered."""
    item = row.questions[position]
    if row.kind == SPRINT:
        return Question.objects.get(pk=item).answer
    if row.kind == TRUTH:
        return 1 if Question.objects.get(pk=item[0]).answer == item[1] else 2
    if row.kind == ORDER:
        return {'order': sorted(range(len(item)), key=lambda place: item[place][1]), 'years': [puzzles.year_name(year) for _, year in item]}
    return item[2] if row.kind in (MATH, TARGET) else item[1] if row.kind in (FIND, BUILDING) else item[0]


def _places(given, size):
    """Is it a list of `size` different places?"""
    return isinstance(given, list) and len(given) == size and all(type(item) is int for item in given) and len(set(given)) == size


def _steps(given, size):
    """Nothing (the player gives up) or one step less than there are numbers: [place, sign, place]."""
    return isinstance(given, list) and len(given) in (0, size - 1) and all(isinstance(step, list) and len(step) == 3 and type(step[0]) is int
        and type(step[2]) is int and step[1] in ('+', '−', '×', ':') for step in given)


def _judge_next(row, position, given):
    """One question after another. A repeated tap changes nothing."""
    if position < len(row.answers):
        return row.answers[position][1]
    item = row.questions[position] if position < len(row.questions) else None
    if row.kind == SPELL:
        fits = isinstance(given, str) and len(given) <= 20
    elif row.kind == ORDER:
        fits = item and _places(given, len(item)) and set(given) == set(range(len(item)))
    elif row.kind == FIND:
        fits = item and type(given) is int and 0 <= given < len(item[0])
    elif row.kind == BUILDING:
        fits = item and (given == [] or _places(given, len(item[0])) and set(given) == set(range(len(item[0]))))
    elif row.kind == TARGET:
        fits = item and _steps(given, len(item[0]))
    else:
        fits = type(given) is int and 1 <= given <= (2 if row.kind == TRUTH else 4)
    if position != len(row.answers) or not fits:
        raise ValidationError('Sahifani yangilang.')
    if row.kind == TARGET:
        right = puzzles.solves(item[0], item[1], given)
    elif row.kind == BUILDING:
        right = ' '.join(item[0][place] for place in given) == item[1]
    else:
        right = given == (_answer_of(row, position)['order'] if row.kind == ORDER else _answer_of(row, position))
    row.answers.append([given, right])
    row.right += right
    return right


def _judge_match(row, word, meaning):
    if type(meaning) is not int or not (0 <= word < WORDS and 0 <= meaning < WORDS and word // BOARD == meaning // BOARD):
        raise ValidationError('Sahifani yangilang.')
    tries = [item for item in row.answers if item[0] == word]
    if any(item[2] for item in tries):
        return True
    right = pairs(row.course.name).get(row.questions['left'][word], ('',))[0] == row.questions['right'][meaning]
    row.answers.append([word, meaning, right])
    row.right += right and not tries  # a pair found after a mistake gives no point
    return right


def _judge_word(row, number, guess):
    """(right, what to show). Fewer tries give more points: from 6 to 1."""
    word, meaning = row.questions[0]
    if number == len(row.answers):
        if not isinstance(guess, str) or len(guess) != len(word) or not set(guess) <= set(''.join(sentences.KEYS[row.course.name])):
            raise ValidationError('Sahifani yangilang.')
        row.answers.append([guess, guess == word, sentences.marks(guess, word)])
        row.right = sentences.TRIES - number if guess == word else 0
    elif number > len(row.answers):
        raise ValidationError('Sahifani yangilang.')
    _, right, marks = row.answers[number]
    return right, {'marks': marks, 'hint': meaning if len(row.answers) >= sentences.HINT else None}


def _judge_groups(row, number, given):
    """(right, what to show). The boards go one after another; the same four tried again change nothing."""
    if number >= len(row.questions) or not _places(given, puzzles.SIDE) or not all(0 <= place < puzzles.SIDE ** 2 for place in given):
        raise ValidationError('Sahifani yangilang.')
    found = sum(item[2] for item in row.answers)
    given, board = sorted(given), row.questions[number]
    name = next((name for name, places in board['groups'] if places == given), None)
    told = {'name': name, 'near': any(len(set(places) & set(given)) == puzzles.SIDE - 1 for _, places in board['groups'])}
    if any(item[:2] == [number, given] for item in row.answers):
        return name is not None, told
    if number != found // puzzles.SIDE:
        raise ValidationError('Sahifani yangilang.')
    row.answers.append([number, given, name is not None])
    row.right += name is not None
    return name is not None, told


@transaction.atomic
def answer(player, pk, first, second):
    """(row, right, what was right). Answers after the time are not counted."""
    player = play._lock(player)
    row = Round.objects.select_related('course').get(pk=pk, player=player, kind__in=NAMES)
    if row.finished_at:
        return row, False, None
    if not left(row):
        return _close(player, row), False, None
    if first < 0:
        raise ValidationError('Sahifani yangilang.')
    if row.kind == MATCH:
        right, correct = _judge_match(row, first, second), None
        over = sum(item[2] for item in row.answers) == WORDS
    elif row.kind == WORD:
        right, correct = _judge_word(row, first, second)
        over = right or len(row.answers) == sentences.TRIES
    elif row.kind == GROUPS:
        right, correct = _judge_groups(row, first, second)
        over = row.right == MOST[GROUPS] or mistakes(row) >= LIMITS[GROUPS]
    else:
        right, correct = _judge_next(row, first, second), _answer_of(row, first)
        if row.kind == FIND:
            correct = {'place': correct, 'mend': row.questions[first][2]}
        over = len(row.answers) == len(row.questions) or mistakes(row) >= LIMITS.get(row.kind, len(row.questions))
    if over:
        _close(player, row)
    else:
        row.save()
    return row, right, correct


@transaction.atomic
def finish(player, pk, stop=False):
    """Close a game whose time is over, or one the player stops: ending early gains nothing."""
    player = play._lock(player)
    row = Round.objects.select_related('course').get(pk=pk, player=player, kind__in=NAMES)
    return row if row.finished_at or (left(row) and not stop) else _close(player, row)


def mistakes(row):
    return sum(not item[2 if row.kind in (MATCH, GROUPS) else 1] for item in row.answers)


def seconds(row):
    return min(SECONDS[row.kind], round((row.finished_at - row.created_at).total_seconds()))


def shown(row):
    """What the page may know: everything except the answers."""
    if row.kind == MATCH:
        return {'words': row.questions, 'done': [item[:2] for item in row.answers if item[2]]}
    if row.kind == GROUPS:
        names = [{tuple(places): name for name, places in board['groups']} for board in row.questions]
        return {'boards': [board['tiles'] for board in row.questions],
            'done': [[number, places, names[number][tuple(places)]] for number, places, right in row.answers if right]}
    if row.kind == WORD:
        return {'rows': [[guess, marks] for guess, _, marks in row.answers], 'size': len(row.questions[0][0]), 'tries': sentences.TRIES,
            'keys': sentences.KEYS[row.course.name], 'hint': row.questions[0][1] if len(row.answers) >= sentences.HINT else None}
    if row.kind == MATH:
        items = [{'text': f'{text} = ?', 'options': [str(option) for option in options]} for text, options, _ in row.questions]
    elif row.kind == FIND:
        items = [{'words': words} for words, *_ in row.questions]
    elif row.kind == BUILDING:
        items = [{'mixed': words, 'text': meaning or 'Maqolni yig‘ing'} for words, _, meaning in row.questions]
    elif row.kind == TARGET:
        items = [{'numbers': numbers, 'goal': goal} for numbers, goal, _ in row.questions]
    elif row.kind == ORDER:
        items = [{'events': [text for text, _ in line]} for line in row.questions]
    elif row.kind == SPELL:
        words = pairs(row.course.name)
        items = [{'text': words.get(word, ('',))[0], 'letters': letters} for word, letters in row.questions]
    else:
        pks = [item if row.kind == SPRINT else item[0] for item in row.questions]
        found = {str(item.pk): item for item in Question.objects.filter(pk__in=pks)}
        items = [{'text': found[pk].text, 'options': [text for _, _, text in found[pk].options]} for pk in pks]
        if row.kind == TRUTH:
            items = [{'text': item['text'], 'claim': item['options'][asked[1] - 1]} for item, asked in zip(items, row.questions, strict=True)]
    return {'items': items, 'position': len(row.answers)}


def review(row):
    """What to remember from this game: (question, right answer)."""
    if row.kind == MATCH:
        words = pairs(row.course.name)
        clean = {item[0] for item in row.answers if item[2]} - {item[0] for item in row.answers if not item[2]}
        return [(word, words[word][0]) for index, word in enumerate(row.questions['left']) if index not in clean and word in words]
    if row.kind == WORD:
        return [tuple(row.questions[0])]
    if row.kind == GROUPS:
        found = {(number, tuple(places)) for number, places, right in row.answers if right}
        return [(name, ', '.join(board['tiles'][place] for place in places)) for number, board in enumerate(row.questions)
            if number <= len(found) // puzzles.SIDE for name, places in board['groups'] if (number, tuple(places)) not in found]
    wrong = [item for item, given in zip(row.questions, row.answers) if not given[1]]
    if row.kind == FIND:
        return [(' '.join(words), f'{words[place]} → {mend}') for words, place, mend in wrong]
    if row.kind == BUILDING:
        return [(sentence, meaning) for _, sentence, meaning in wrong]
    if row.kind == TARGET:
        return [(f'{", ".join(map(str, numbers))} → {goal}', text) for numbers, goal, text in wrong]
    if row.kind == ORDER:
        return [(text, puzzles.year_name(year)) for year, text in sorted({(year, text) for line in wrong for text, year in line})]
    if row.kind == MATH:
        return [(text, options[place - 1]) for text, options, place in wrong]
    if row.kind == SPELL:
        words = pairs(row.course.name)
        return [(words.get(word, ('',))[0], word) for word, _ in wrong]
    pks = [item if row.kind == SPRINT else item[0] for item in wrong]
    found = {str(item.pk): item for item in Question.objects.filter(pk__in=pks)}
    return [(found[pk].text, found[pk].options[found[pk].answer - 1][2]) for pk in pks]


def best_of_week(course=None, kind=None, without=None):
    """{(kind, course): ranked rows}: each player's best game this week. More right answers first, then less time."""
    today = tashkent_today()
    rows = Round.objects.filter(kind__in=[kind] if kind else NAMES, day__gte=today - timedelta(days=today.weekday()), right__gt=0,
        finished_at__isnull=False, player__hidden_at__isnull=True)
    if course:
        rows = rows.filter(course=course)
    if without:
        rows = rows.exclude(pk=without.pk)
    best = {}
    for game, subject, player, name, full_name, state, right, began, ended in rows.order_by().values_list('kind', 'course', 'player',
            'player__name', 'player__student__full_name', 'player__student__status', 'right', 'created_at', 'finished_at'):
        spent = min(SECONDS[game], round((ended - began).total_seconds()))
        board = best.setdefault((game, subject), {})
        old = board.get(player)
        if old is None or (-right, spent) < (-old['score'], old['seconds']):
            board[player] = {'player': player, 'full': full_name or name, 'score': right, 'seconds': spent, 'member': state == 'active'}
    boards = {}
    for key, board in best.items():
        ranked, last = sorted(board.values(), key=lambda row: (-row['score'], row['seconds'], row['full'])), None
        for index, row in enumerate(ranked, 1):
            row['rank'] = last['rank'] if last and (last['score'], last['seconds']) == (row['score'], row['seconds']) else index
            last = row
        boards[key] = ranked
    return boards


def board(player, kind, course):
    """The rating of one game in one subject, ready for the page."""
    rows = best_of_week(course, kind).get((kind, course.pk), [])
    for row in rows:
        row['me'] = row['player'] == player.pk
        row['name'] = row['full'] if row['me'] else short_name(row['full'])
    mine = next((row for row in rows if row['me']), None) or {'name': player.name, 'score': 0, 'rank': None, 'me': True}
    return _shown(rows, mine, OPEN_TOP)


def progress(player, row):
    """How this game moved the player in the week's rating: {'rank', 'before', 'passed', 'best', 'next'}."""
    after = best_of_week(row.course, row.kind).get((row.kind, row.course_id), [])
    before = best_of_week(row.course, row.kind, without=row).get((row.kind, row.course_id), [])
    now = next((item for item in after if item['player'] == player.pk), None)
    old = next((item for item in before if item['player'] == player.pk), None)
    if now is None:
        return None
    above = [item for item in after if item['rank'] < now['rank']]
    return {'rank': now['rank'], 'total': len(after), 'before': old and old['rank'], 'best': now['score'],
        'record': old is None or (now['score'], -now['seconds']) > (old['score'], -old['seconds']),
        'passed': max(old['rank'] - now['rank'], 0) if old else 0,
        'next': above and {'name': short_name(above[-1]['full']), 'score': above[-1]['score']}}
