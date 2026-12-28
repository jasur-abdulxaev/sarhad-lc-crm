"""Battle of schools (D54, D88): XP and the coins of lessons are added up for a school, 1 coin for 1 XP; this week and in all.

The sum, not the average, is on purpose: the way to win is to bring schoolmates.
"""
import re
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Sum, Value
from django.db.models.functions import Coalesce

from academics.lessons import tashkent_today
from gamification.models import CoinEntry
from gamification.selectors import add_ranks
from .models import DailyQuiz, Player, Round, School
from .rating import OPEN_TOP, short_name

MIN_PLAYERS = 3  # one strong player is not a school
LOCK = timedelta(days=30)  # nobody jumps to the winning school at the end of the week
TOP_PLAYERS = 10


def normal(text):
    """(name, key): "12", "12 maktab" and "12-Maktab" are the same school."""
    name = ' '.join(text.split())
    number = re.fullmatch(r'0*([1-9]\d{0,2})(?:\s*-?\s*maktab)?', name, re.I | re.ASCII)
    if number:
        name = f'{number[1]}-maktab'
    return name, name.casefold()


def week(last=False):
    today = tashkent_today()
    start = today - timedelta(days=today.weekday() + (7 if last else 0))
    return start, start + timedelta(days=7)


def locked_until(player):
    """The first day a player may change school, or None when it is open now."""
    if not player.school_id or player.school.hidden_at:
        return None
    day = player.school_since + LOCK
    return day if day > tashkent_today() else None


@transaction.atomic
def choose(player, *, number='', school_id=None):
    if school_id:
        school = School.objects.filter(pk=school_id, hidden_at__isnull=True).first()
        if school is None:
            raise ValidationError('Bu maktab ro‘yxatda yo‘q.')
    else:
        if not re.fullmatch(r'0*[1-9]\d{0,2}', number.strip(), re.ASCII):
            raise ValidationError('Maktab raqamini yozing. Masalan: 12.')
        name, key = normal(number)
        school = School.objects.get_or_create(key=key, defaults={'name': name})[0]
        if school.hidden_at:
            raise ValidationError('Bu maktab ro‘yxatdan olingan.')
    player = Player.objects.select_for_update(of=('self',)).select_related('school').get(pk=player.pk)
    if player.school_id == school.pk:
        return school
    if locked_until(player):
        raise ValidationError('Maktabni 30 kunda bir marta almashtirish mumkin.')
    # The first choice brings this week's XP along; a later change starts from today.
    player.school_since = tashkent_today() if player.school_id else week()[0]
    player.school = school
    player.save(update_fields=['school', 'school_since', 'updated_at'])
    return school


def _scores(period, school_id=None):
    """{player: [school, name, xp, coins]} for everyone who earned something for a visible school.

    `period` is 'week', 'last' (the week before) or 'all'. Coins are those a teacher gave in class, less the ones taken back.
    """
    people = {}

    def add(pk, school, name, xp=0, coins=0):
        row = people.setdefault(pk, [school, name, 0, 0])
        row[2] += xp
        row[3] += coins

    def scoped(rows, path, day='day'):
        # A pupil who left keeps playing as a guest, so rounds count for everybody.
        rows = rows.filter(**{f'{path}__school__isnull': False, f'{path}__school__hidden_at__isnull': True,
            f'{path}__hidden_at__isnull': True, f'{day}__gte': F(f'{path}__school_since')})
        if period != 'all':
            start, end = week(period == 'last')
            rows = rows.filter(**{f'{day}__gte': start, f'{day}__lt': end})
        if school_id:
            rows = rows.filter(**{f'{path}__school': school_id})
        return rows.order_by()

    for row in scoped(Round.objects.filter(xp__gt=0), 'player').values('player').annotate(total=Sum('xp')).values_list(
            'player', 'player__school', 'player__name', 'player__student__full_name', 'total'):
        add(row[0], row[1], row[3] or row[2], row[4])
    for row in scoped(DailyQuiz.objects.filter(xp__gt=0, student__status='active'), 'student__player').values('student__player').annotate(
            total=Sum('xp')).values_list('student__player', 'student__player__school', 'student__full_name', 'total'):
        add(*row)
    pupil = 'wallet__student'
    for player, school, name, coins in scoped(CoinEntry.objects.filter(kind=CoinEntry.Kind.EARN, wallet__student__status='active'),
            f'{pupil}__player', 'created_at__date').values(f'{pupil}__player').annotate(
            total=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0)))).values_list(
            f'{pupil}__player', f'{pupil}__player__school', f'{pupil}__full_name', 'total'):
        if coins > 0:
            add(player, school, name, coins=coins)
    return people


def table(school=None, period='week'):
    """Ranked schools; a school with fewer than MIN_PLAYERS waits for its schoolmates."""
    found = {}
    for pk, _, xp, coins in _scores(period).values():
        row = found.setdefault(pk, {'score': 0, 'xp': 0, 'coins': 0, 'people': 0})
        row['score'] += xp + coins
        row['xp'] += xp
        row['coins'] += coins
        row['people'] += 1
    names = dict(School.objects.filter(pk__in=found).values_list('pk', 'name'))
    rows = add_ranks(sorted(({**row, 'name': names[pk], 'mark': names[pk].split('-')[0][:3], 'me': school is not None and pk == school.pk} for pk, row in found.items()
        if row['people'] >= MIN_PLAYERS), key=lambda row: (-row['score'], row['name'])))
    mine = None
    if school:
        mine = next((row for row in rows if row['me']), None) or {
            'score': 0, 'xp': 0, 'coins': 0, 'people': 0, **found.get(school.pk, {}), 'name': school.name, 'rank': None, 'me': True}
        mine['need'] = max(MIN_PLAYERS - mine['people'], 0)
        above = [row['score'] for row in rows if row['score'] > mine['score']]
        mine['gap'] = min(above) - mine['score'] + 1 if above and mine['rank'] else 0
    return {'podium': rows[:3], 'rest': rows[3:OPEN_TOP], 'rows': rows[:OPEN_TOP], 'mine': mine}


def heroes(player, period='week'):
    """Best players of the player's own school."""
    rows = [{'name': name if pk == player.pk else short_name(name), 'score': xp + coins, 'me': pk == player.pk}
        for pk, (_, name, xp, coins) in _scores(period, player.school_id).items()]
    return add_ranks(sorted(rows, key=lambda row: (-row['score'], row['name'])))[:TOP_PLAYERS]
