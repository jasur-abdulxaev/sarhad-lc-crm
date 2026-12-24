"""What a teacher earns and which of their own pupils paid (D60, read only).

The money rules are payroll's (D08): a share arises when money lands on an invoice, by the percentage agreed for
each lesson. Lines that management already posted are taken as they are; newer payments are worked out the same way,
so the teacher does not wait for the posting.
"""
from collections import defaultdict
from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Exists, OuterRef, Q, Sum
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from academics.lessons import tashkent_today
from academics.models import Enrollment, LessonSession, Student
from billing.invoicing import calculate
from billing.models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment
from billing.selectors import invoices_with_debt

from .models import CashEntry, PayrollLine, PayrollPosition, PayrollSource, SalaryAgreement
from .payroll import shares_for
from .reports import bounds

STATES = {'paid': 'To‘lagan', 'partial': 'Chala', 'debt': 'To‘lamagan', 'none': 'Hisob yozilmagan'}


class _Shares:
    """The teacher's part of any sum on an invoice."""

    def __init__(self, teacher, groups):
        self.me, self.unknown = str(teacher.pk), False
        self.lessons = {str(pk): (str(who), day) for pk, who, day in
            LessonSession.objects.filter(group__in=groups).values_list('pk', 'teacher', 'local_date')}
        self.rates = defaultdict(list)
        for row in SalaryAgreement.objects.filter(teacher__in=LessonSession.objects.filter(group__in=groups).values('teacher')):
            self.rates[str(row.teacher_id)].append(row)

    def weights(self, ids):
        """Payroll's weights; a missing agreement counts as nothing and is reported when it is the teacher's own."""
        rows = []
        for pk in ids:
            who, day = self.lessons.get(pk, ('', None))
            rate = next((row.percentage for row in self.rates[who]
                if row.start_date <= day and (row.end_date is None or row.end_date >= day)), None) if day else None
            self.unknown |= rate is None and who == self.me
            rows.append({'teacher': who, 'rate': str(rate or 0)})
        return rows

    def teaches(self, ids):
        return any(self.lessons.get(pk, ('',))[0] == self.me for pk in ids)

    def of(self, amount, weights):
        return shares_for(amount, weights).get(self.me, 0) if weights else 0


def _pending(shares, groups, bases):
    """[(moment, sum)] of payments and returns that management has not posted to payroll yet."""
    events = []
    fresh = Allocation.objects.filter(invoice__enrollment__group__in=groups).exclude(
        Exists(PayrollPosition.objects.filter(allocation=OuterRef('pk'))))
    left = {}
    for row in fresh.select_related('invoice'):
        weights = shares.weights(bases.get(row.invoice_id, row.invoice.calculation).get('eligible_ids') or [])
        left[row.pk] = [row.amount, weights]
        events.append((row.effective_at or row.created_at, shares.of(row.amount, weights)))
    posted = PayrollSource.objects.filter(kind='reversal', source_id=OuterRef('pk'))
    returns = AllocationReversal.objects.filter(allocation__invoice__enrollment__group__in=groups).exclude(Exists(posted))
    returns = list(returns.select_related('refund').order_by('created_at'))
    if returns:
        for row in PayrollPosition.objects.filter(allocation__invoice__enrollment__group__in=groups):
            left[row.pk] = [row.remaining, row.weights]
    for row in returns:
        before, weights = left[row.allocation_id]
        after = max(before - row.amount, 0)
        left[row.allocation_id][0] = after
        events.append((row.refund.paid_at if row.refund_id else row.created_at, shares.of(after, weights) - shares.of(before, weights)))
    return events


def _amount(rows):
    return rows.aggregate(value=Sum('amount'))['value'] or 0


def overview(teacher, month, *, estimate=True):
    start, end = bounds(month)
    groups = LessonSession.objects.filter(teacher=teacher).values('group')
    shares = _Shares(teacher, groups)
    # The last repricing says which lessons an invoice pays for.
    bases = dict(InvoiceAdjustment.objects.filter(invoice__enrollment__group__in=groups).exclude(calculation={}).order_by(
        'created_at').values_list('invoice', 'calculation'))
    invoices = invoices_with_debt(Invoice.objects.filter(enrollment__group__in=groups, billing_month__lte=month)).filter(
        Q(billing_month=month) | Q(debt__gt=0)).select_related('enrollment__student', 'enrollment__group').order_by(
        'enrollment__group__name', 'enrollment__student__full_name', 'billing_month')
    rows, older = [], []
    for invoice in invoices:
        base = bases.get(invoice.pk, invoice.calculation)
        ids = base.get('eligible_ids') or []
        if not shares.teaches(ids):
            continue
        weights = shares.weights(ids)
        due, paid = invoice.net + invoice.adjusted, invoice.allocated - invoice.reversed_amount
        mine = shares.of(paid, weights)
        row = {'student': invoice.enrollment.student, 'group': invoice.enrollment.group, 'month': invoice.billing_month,
            'price': base.get('monthly_price', invoice.gross), 'gross': base.get('gross', invoice.gross),
            'discount': base.get('discount', invoice.discount), 'due': due, 'paid': paid, 'left': invoice.debt, 'mine': mine,
            'more': max(shares.of(paid + invoice.debt, weights) - mine, 0),
            'state': 'paid' if invoice.debt <= 0 else 'partial' if paid > 0 else 'debt'}
        (rows if invoice.billing_month == month else older).append(row)
    waiting = Enrollment.objects.filter(join_date__lt=end.date(), student__status=Student.Status.ACTIVE).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=month)).filter(
        group__in=LessonSession.objects.filter(teacher=teacher, local_date__gte=month, local_date__lt=end.date()).values('group')).exclude(
        Exists(Invoice.objects.filter(enrollment=OuterRef('pk'), billing_month=month))).select_related('student', 'group')
    for enrollment in waiting:
        row = {'student': enrollment.student, 'group': enrollment.group, 'month': month, 'state': 'none', 'paid': 0, 'mine': 0,
            'due': None, 'left': 0, 'more': 0}
        if estimate:
            try:
                base = calculate(enrollment, month)
                row.update(price=base['monthly_price'], gross=base['gross'], discount=base['discount'], due=base['net'], left=base['net'],
                    more=shares.of(base['net'], shares.weights(base['eligible_ids'])))
            except ValidationError:
                pass  # the timetable or the tariff is not ready, so no honest number exists yet
        rows.append(row)
    by_group = {}
    for row in sorted(rows, key=lambda row: (row['group'].name, row['student'].full_name)):
        block = by_group.setdefault(row['group'].pk, {'group': row['group'], 'rows': [], 'due': 0, 'paid': 0, 'left': 0, 'mine': 0,
            'more': 0, 'done': 0})
        row['label'] = STATES[row['state']]
        block['rows'].append(row)
        block['done'] += row['state'] == 'paid'
        for key in ('due', 'paid', 'left', 'mine', 'more'):
            block[key] += row[key] or 0
    pending, now = _pending(shares, groups, bases), timezone.now()
    lines = PayrollLine.objects.filter(teacher=teacher, source__effective_at__lte=now)
    payouts = CashEntry.objects.filter(kind='payout', teacher=teacher, paid_at__lte=now)
    earned = _amount(lines.filter(source__effective_at__gte=start, source__effective_at__lt=end)) + sum(
        amount for moment, amount in pending if start <= moment < end)
    from_rows = sum(row['mine'] for row in rows)
    rates = SalaryAgreement.objects.filter(teacher=teacher, start_date__lt=end.date()).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=month)).order_by('start_date').values_list('percentage', flat=True)
    count = {state: sum(row['state'] == state for row in rows) for state in STATES}
    return {'month': month, 'groups': list(by_group.values()), 'older': older, 'count': count, 'pupils': len(rows),
        'parts': [(state, count[state], STATES[state]) for state in STATES if count[state]],
        'rates': [f'{rate.normalize():f}' for rate in rates], 'unknown': shares.unknown or not rates,
        'due': sum(row['due'] or 0 for row in rows), 'paid': sum(row['paid'] for row in rows),
        'earned': earned, 'from_rows': from_rows, 'from_other': earned - from_rows,
        'more': sum(row['more'] for row in rows + older), 'older_more': sum(row['more'] for row in older),
        'given': _amount(payouts.filter(paid_at__gte=start, paid_at__lt=end)),
        'balance': _amount(lines) + sum(amount for _, amount in pending) - _amount(payouts)}


def _month(value):
    this = tashkent_today().replace(day=1)
    try:
        chosen = date.fromisoformat(value or '').replace(day=1)
    except ValueError:
        return this
    return min(max(chosen, date(2020, 1, 1)), this)


@login_required
@require_GET
def page(request):
    """Only the teacher's own money: the address takes no teacher, so nobody can ask for another's."""
    if request.user.role != request.user.Role.TEACHER:
        raise PermissionDenied
    month = _month(request.GET.get('month'))
    before = date(month.year - (month.month == 1), (month.month - 2) % 12 + 1, 1)
    after = date(month.year + (month.month == 12), month.month % 12 + 1, 1)
    return render(request, 'reporting/my_pay.html', {'pay': overview(request.user, month), 'before': before,
        'after': after if after <= tashkent_today() else None})
