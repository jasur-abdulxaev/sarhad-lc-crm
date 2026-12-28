"""One honest picture of how much a pupil or a guest has worked (D77). Badges and ranks are both built from it.

Every number comes straight from the records, nothing is stored, so a corrected mark or a returned coin corrects the
rank too. Work inside the app counts up to a daily limit: time and habit make a rank, not one long night.
"""
from collections import defaultdict

from django.db.models import Count, Exists, F, OuterRef, Q, Sum, Value
from django.db.models.functions import Coalesce

from academics.models import SessionRoster
from gamification.models import CoinEntry
from . import games, play, practice, quests
from .models import DailyQuiz, Invite, Round

A_DAY = {'right': 30, 'perfect': 3, 'games': 5}  # more than this in one day is good practice, but adds nothing here
CAME = ('present', 'late')


def _in_app(player):
    student = player.student_id
    days = defaultdict(lambda: {'right': 0, 'perfect': 0, 'games': 0, 'quests': 0})
    rounds = Round.objects.filter(player=player, finished_at__isnull=False).order_by().values('day').annotate(
        correct=Sum('right', filter=Q(kind='practice')), perfect=Count('pk', filter=Q(kind='practice', right=play.SIZE)),
        games=Count('pk', filter=Q(kind__in=games.NAMES, right__gt=0)), quests=Count('pk', filter=Q(kind=quests.QUEST)))
    for row in rounds:
        days[row['day']].update(right=row['correct'] or 0, perfect=row['perfect'], games=row['games'], quests=row['quests'])
    if student:
        for day, right in DailyQuiz.objects.filter(student=student, finished_at__isnull=False).order_by().values_list('day', 'right'):
            days[day]['right'] += right
            days[day]['perfect'] += right == practice.SIZE
    return days


def _lessons(student):
    """Lessons visited, and the longest row of them. An excused lesson neither helps nor breaks the row."""
    came = best = run = 0
    marks = SessionRoster.objects.filter(student=student).exclude(session__status='cancelled').exclude(
        mark__in=['unmarked', 'excused']).order_by('session__local_date', 'session__starts_at').values_list('mark', flat=True)
    for mark in marks:
        run = run + 1 if mark in CAME else 0
        came += mark in CAME
        best = max(best, run)
    return came, best


def of(player):
    days, student = _in_app(player), player.student_id
    found = {name: sum(min(day[name], most) for day in days.values()) for name, most in A_DAY.items()}
    found.update(quests=sum(day['quests'] for day in days.values()), days=len(days), streak=practice.streak_of(set(days))['best'],
        lessons=0, row=0, exams=0, coins=0, friends=0, joined=0)
    if student:
        found['lessons'], found['row'] = _lessons(student)
        found['exams'] = SessionRoster.objects.filter(student=student, exam_score__gte=90).count()
        coins = CoinEntry.objects.filter(wallet_id=student, kind=CoinEntry.Kind.EARN).aggregate(
            total=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0))))['total'] or 0
        found['coins'] = max(coins, 0)
        invited = Invite.objects.filter(inviter=student)
        found['friends'] = invited.filter(student__isnull=False).count()
        # An empty account is not a friend: they must have finished something, or study here.
        played = Round.objects.filter(player=OuterRef('friend'), finished_at__isnull=False)
        found['joined'] = invited.filter(Q(student__isnull=False) | Exists(played)).count()
    return found
