"""Monthly rating for pupils: inside one group, or inside one course across the centre (D45)."""
from datetime import timedelta

from django.db.models import F, Q, Sum, Value
from django.db.models.functions import Coalesce

from academics.lessons import tashkent_today
from academics.models import Enrollment
from gamification.models import CoinEntry
from gamification.selectors import add_ranks, month_range
from .models import DailyQuiz, Round

TOP = 20
OPEN_TOP = 100
LEAGUE_MIN = 3  # a group of one or two pupils would win by one good day


def _current(today):
    return Enrollment.objects.filter(join_date__lte=today, group__status='active', student__status='active').filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=today))


def scopes(student, by):
    """The pupil's own groups, or own courses, as (id, name). Nothing else can be opened."""
    field = 'group__course' if by == 'course' else 'group'
    return list(_current(tashkent_today()).filter(student=student).order_by(f'{field}__name').values_list(
        f'{field}_id', f'{field}__name').distinct())


def short_name(full_name):
    """Pupils of other groups are strangers: show the first word and one initial."""
    first, *rest = full_name.split()
    return f'{first} {rest[0][0]}.' if rest else first


def rating(student, by, scope_id):
    """Top rows and the pupil's own row. Same score as the CRM rating: coins awarded this month, less reversals."""
    today = tashkent_today()
    field = 'group__course' if by == 'course' else 'group'
    pupils = dict(_current(today).filter(**{field: scope_id}).values_list('student_id', 'student__full_name'))
    start, end = month_range(today)
    scores = dict(CoinEntry.objects.filter(**{field: scope_id}, kind=CoinEntry.Kind.EARN, created_at__gte=start,
        created_at__lt=end, wallet_id__in=pupils).order_by().values('wallet_id').annotate(
        score=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0)))).values_list('wallet_id', 'score'))
    rows = [{'name': name if by == 'group' or pk == student.pk else short_name(name), 'score': scores.get(pk, 0),
        'me': pk == student.pk} for pk, name in pupils.items()]
    rows = add_ranks(sorted(rows, key=lambda row: (-row['score'], row['name'])))
    mine = next((row for row in rows if row['me']), None)
    return _shown(rows, mine, TOP)


def _shown(rows, mine, top):
    above = [row['score'] for row in rows if mine and row['score'] > mine['score']]
    return {'podium': [row for row in rows[:3] if row['score'] > 0], 'rest': [row for index, row in enumerate(rows[:top])
        if index > 2 or row['score'] <= 0], 'gap': min(above) - mine['score'] + 1 if above else 0,
        'rows': rows[:top], 'mine': mine, 'total': len(rows), 'outside': mine is not None and mine not in rows[:top]}


def league(student, course_id, last_week=False):
    """Groups of one subject this week: right daily answers per pupil, so a big group has no advantage (D50)."""
    today = tashkent_today()
    start = today - timedelta(days=today.weekday() + (7 if last_week else 0))
    members, names = {}, {}
    for group, name, pupil in _current(today).filter(group__course=course_id).values_list(
            'group_id', 'group__name', 'student_id').distinct():
        names[group] = name
        members.setdefault(group, set()).add(pupil)
    # Every subject of the pupil counts: subjects alternate by day, and nobody should lose for having two.
    right = dict(DailyQuiz.objects.filter(student__in=set().union(*members.values()), day__gte=start,
        day__lt=start + timedelta(days=7)).order_by().values('student').annotate(total=Sum('right')).values_list('student', 'total'))
    rows = [{'name': names[group], 'score': round(sum(right.get(pupil, 0) for pupil in pupils) / len(pupils), 1),
        'pupils': len(pupils), 'me': student.pk in pupils} for group, pupils in members.items() if len(pupils) >= LEAGUE_MIN]
    return add_ranks(sorted(rows, key=lambda row: (-row['score'], row['name'])))


def overall(player):
    """Everybody's XP this week, guests and pupils together (D53). A new week gives everyone a new chance."""
    today = tashkent_today()
    start = today - timedelta(days=today.weekday())
    people = {}

    def add(key, name, member, xp):
        row = people.setdefault(key, {'name': name, 'member': member, 'score': 0})
        row['score'] += xp

    for pk, name, student, full_name, state, xp in Round.objects.filter(day__gte=start, player__hidden_at__isnull=True).order_by().values(
            'player').annotate(total=Sum('xp')).values_list('player', 'player__name', 'player__student', 'player__student__full_name',
            'player__student__status', 'total'):
        add(student or pk, full_name or name, state == 'active', xp)
    for student, name, xp in DailyQuiz.objects.filter(day__gte=start, student__status='active').exclude(
            student__player__hidden_at__isnull=False).order_by().values('student').annotate(total=Sum('xp')).values_list(
            'student', 'student__full_name', 'total'):
        add(student, name, True, xp)
    me = player.student_id or player.pk
    rows = [{'name': row['name'] if key == me else short_name(row['name']), 'score': row['score'], 'member': row['member'], 'me': key == me}
        for key, row in people.items() if row['score'] > 0]
    rows = add_ranks(sorted(rows, key=lambda row: (-row['score'], row['name'])))
    mine = next((row for row in rows if row['me']), None) or {'name': player.name, 'score': 0, 'rank': None, 'me': True}
    return _shown(rows, mine, OPEN_TOP)
