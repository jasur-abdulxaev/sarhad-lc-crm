from datetime import datetime
from zoneinfo import ZoneInfo

from django.core.exceptions import PermissionDenied
from django.db.models import BigIntegerField, Case, F, Q, Sum, Value, When
from django.db.models.functions import Coalesce
from django.http import Http404

from accounts.policies import is_management
from academics.lessons import tashkent_today
from academics.models import Enrollment, Group, Student
from academics.selectors import current_groups
from .models import CoinCategory, CoinEntry, Reward


def groups_for(actor):
    if is_management(actor):
        return Group.objects.filter(status='active')
    return current_groups(actor)


def student_rows(actor, group_id):
    if not groups_for(actor).filter(pk=group_id).exists():
        raise Http404
    today = tashkent_today()
    ids = Enrollment.objects.filter(group_id=group_id, join_date__lte=today).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=today)).values('student_id')
    students = Student.objects.filter(pk__in=ids, status='active')
    # Correction debt belongs only to management. Teacher projections never
    # contain raw negative balance or other private student/model fields.
    balance = Case(When(coinwallet__balance__gt=0, then='coinwallet__balance'), default=Value(0), output_field=BigIntegerField())
    if is_management(actor):
        balance = Coalesce('coinwallet__balance', Value(0), output_field=BigIntegerField())
    return students.annotate(coin_balance=balance).values('id', 'full_name', 'internal_code',
        'coin_balance').order_by('full_name')


def entries_for(actor):
    qs = CoinEntry.objects.all()
    if is_management(actor):
        return qs
    if not actor.is_active or actor.role != 'TEACHER':
        raise PermissionDenied
    # D36: a teacher sees only their own changes, and only in groups they currently teach.
    group_changes = [CoinEntry.Kind.EARN, CoinEntry.Kind.DEDUCTION]
    groups = current_groups(actor).values('pk')
    return qs.filter(Q(kind__in=group_changes, actor=actor, group__in=groups)
                     | Q(kind='reversal', reversal_of__actor=actor, reversal_of__kind__in=group_changes,
                         reversal_of__group__in=groups))


def catalog_rows():
    return Reward.objects.filter(is_active=True).values('id', 'name', 'coin_price', 'stock')


def category_rows():
    return CoinCategory.objects.filter(is_active=True).values('id', 'name', 'suggested_amount')


def month_range(today):
    first = today.replace(day=1)
    next_month = first.replace(year=first.year + 1, month=1) if first.month == 12 else first.replace(month=first.month + 1)
    zone = ZoneInfo('Asia/Tashkent')
    start, end = [datetime.combine(day, datetime.min.time(), zone) for day in (first, next_month)]
    return start, end


def add_ranks(rows):
    """Rows sorted by score, highest first; equal scores share a rank."""
    last, rank = None, 0
    for index, row in enumerate(rows, 1):
        if row['score'] != last:
            rank = index
        row['rank'] = rank
        last = row['score']
    return rows


def leaderboard(actor, group_id):
    if not groups_for(actor).filter(pk=group_id).exists():
        raise Http404
    start, end = month_range(tashkent_today())
    awards = CoinEntry.objects.filter(group_id=group_id, kind='earn', created_at__gte=start, created_at__lt=end)
    if not is_management(actor):
        awards = awards.filter(wallet_id__in=[row['id'] for row in student_rows(actor, group_id)])
    rows = list(awards.values('wallet_id', 'wallet__student__full_name', 'wallet__student__internal_code').annotate(
        score=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0)), output_field=BigIntegerField()),
    ).order_by('-score', 'wallet__student__full_name', 'wallet_id'))
    return add_ranks(rows)
