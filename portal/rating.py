"""Monthly rating for pupils: inside one group, or inside one course across the centre (D45)."""
from django.db.models import F, Q, Sum, Value
from django.db.models.functions import Coalesce

from academics.lessons import tashkent_today
from academics.models import Enrollment
from gamification.models import CoinEntry
from gamification.selectors import add_ranks, month_range

TOP = 20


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
    return {'rows': rows[:TOP], 'mine': mine, 'total': len(rows), 'outside': mine is not None and mine not in rows[:TOP]}
