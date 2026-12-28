"""Badges with six stages (D75, D76). They come straight from the records, so a corrected mark corrects the badge too."""
from django.db.models import Count, F, Q, Sum, Value
from django.db.models.functions import Coalesce

from academics.models import SessionRoster
from gamification.models import CoinEntry
from . import games, play, practice, quests
from .models import DailyQuiz, Invite, Round

LEVELS = ('', 'Bronza', 'Kumush', 'Oltin', 'Yoqut', 'Olmos', 'Afsona')
PLAY = (  # open to everybody: name, icon, what to do, how many for each stage
    ('Olov', 'flame', '{} kun ketma-ket savol yeching', (3, 7, 30, 60, 120, 365)),
    ('Bilimdon', 'book', '{} ta to‘g‘ri javob toping', (50, 250, 1000, 2500, 5000, 10000)),
    ('Bexato', 'star', '{} marta 5 savolni xatosiz yeching', (1, 10, 50, 100, 250, 500)),
    ('O‘yinchi', 'game', '{} ta o‘yinni tugating', (5, 30, 100, 250, 500, 1000)),
    ('Vazifachi', 'check', '{} kun hamma vazifani bajaring', (1, 10, 50, 100, 200, 365)),
)
CENTRE = (  # only for pupils of Sarhad
    ('Intizomli', 'calendar', '{} ta darsga ketma-ket keling', (5, 10, 30, 60, 100, 150)),
    ('A’lochi', 'cap', 'imtihondan {} marta 90 yoki undan ko‘p ball oling', (1, 3, 10, 15, 20, 25)),
    ('Faol o‘quvchi', 'coin', 'darslarda {} coin yig‘ing', (100, 500, 2000, 3000, 5000, 8000)),
    ('Do‘st', 'friends', '{} ta do‘stingiz Sarhad o‘quvchisi bo‘lsin', (1, 3, 10, 15, 20, 30)),
)


def _lessons_in_a_row(student):
    best = run = 0
    marks = SessionRoster.objects.filter(student=student).exclude(session__status='cancelled').exclude(
        mark__in=['unmarked', 'excused']).order_by('session__local_date', 'session__starts_at').values_list('mark', flat=True)
    for mark in marks:
        run = run + 1 if mark in ('present', 'late') else 0
        best = max(best, run)
    return best


def _played(player):
    student = player.student if player.student_id else None
    found = Round.objects.filter(player=player, finished_at__isnull=False).aggregate(
        correct=Sum('right', filter=Q(kind='practice')), perfect=Count('pk', filter=Q(kind='practice', right=play.SIZE)),
        games=Count('pk', filter=Q(kind__in=games.NAMES, right__gt=0)), quests=Count('pk', filter=Q(kind=quests.QUEST)))
    daily = DailyQuiz.objects.filter(student=student).aggregate(correct=Sum('right'),
        perfect=Count('pk', filter=Q(finished_at__isnull=False, right=practice.SIZE))) if student else {'correct': 0, 'perfect': 0}
    return ((practice.streak(student) if student else play.streak(player))['best'], (found['correct'] or 0) + (daily['correct'] or 0),
        found['perfect'] + daily['perfect'], found['games'], found['quests'])


def _studied(student):
    coins = CoinEntry.objects.filter(wallet_id=student.pk, kind=CoinEntry.Kind.EARN).aggregate(
        total=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0))))['total'] or 0
    return (_lessons_in_a_row(student), SessionRoster.objects.filter(student=student, exam_score__gte=90).count(), max(coins, 0),
        Invite.objects.filter(inviter=student, student__isnull=False).count())


def _row(plan, have):
    name, icon, about, goals = plan
    level = sum(have >= goal for goal in goals)
    goal = goals[min(level, len(goals) - 1)]
    return {'name': name, 'icon': icon, 'level': level, 'title': LEVELS[level], 'full': level == len(goals),
        'next': LEVELS[min(level + 1, len(goals))], 'about': about.format(goal), 'have': min(have, goal), 'goal': goal}


def of(player):
    """Every badge of a pupil or a guest. `near` is the level that needs the least more work."""
    rows = [_row(plan, have) for plan, have in zip(PLAY, _played(player), strict=True)]
    centre = [_row(plan, have) for plan, have in zip(CENTRE, _studied(player.student), strict=True)] if player.student_id else []
    both = rows + centre
    # The phone compares this with what it saw last time and tells about a new level (miniapp.js).
    seen = ','.join(f"{row['name']}:{row['level']}" for row in both)
    best = max(both, key=lambda row: row['level'])
    stages = [{'level': level, 'title': title, 'icon': best['icon']} for level, title in enumerate(LEVELS) if level]
    return {'stages': stages, 'play': rows, 'centre': centre, 'rows': both, 'best': best, 'locked': 0 if centre else len(CENTRE), 'done': sum(row['level'] for row in both),
        'all': len(stages) * len(both), 'near': max((row for row in both if not row['full']), key=lambda row: row['have'] / row['goal'], default=None),
        'seen': seen, 'account': str(player.pk)}
