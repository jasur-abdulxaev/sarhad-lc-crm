"""One month's bills for every pupil at once (D69).

The page counts and shows them, the button saves exactly the bills that were shown. A pupil who already has the month's
bill is left out, so pressing it again later only adds the pupils who joined since.
"""
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Max, Q
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from academics.models import Enrollment, Group, LessonSession
from academics.services import Conflict, _actor
from accounts.policies import management_required
from . import invoicing, services
from .models import Invoice
from .selectors import open_payments

REASON = 'Oylik hisob: oyning {} ta darsi jadval saytga kiritilishidan oldin o‘tgan'


def months(today):
    """Last month for the forgotten ones, this month, and the next one ahead of time."""
    this = today.replace(day=1)
    return (this - timedelta(days=1)).replace(day=1), this, (this + timedelta(days=31)).replace(day=1)


def _timetable(group, month):
    """(lessons before the timetable was entered, the day it stops in the middle of the month)."""
    end = invoicing.month_dates(month)[1]
    lessons = LessonSession.objects.filter(group=group, makeup_for__isnull=True, billing_superseded=False)
    last = lessons.aggregate(day=Max('local_date'))['day']
    stops = None
    if last and month <= last <= end:
        weekdays = {day.weekday() for day in lessons.filter(local_date__gte=month).values_list('local_date', flat=True)}
        if any((last + timedelta(days=number)).weekday() in weekdays for number in range(1, (end - last).days + 1)):
            stops = last
    return invoicing.lessons_before_the_timetable(group, month), stops


def _bill(enrollment, month, timetable):
    """The bill as it will be saved, or ValidationError with what has to be done first."""
    invoicing.check_status(enrollment, month)
    bill = invoicing.calculate(enrollment, month)
    earlier, stops = timetable
    if stops:
        raise ValidationError(f'Guruh jadvali {stops:%d.%m.%Y} da tugaydi. Jadvalni uzaytiring yoki hisobni alohida chiqaring.')
    if enrollment.group.monthly_price == 0 and bill['monthly_price'] == 0 and enrollment.price_override is None and not bill['terms_id']:
        raise ValidationError('Guruhning oylik narxi yozilmagan.')
    price, net = bill['monthly_price'], bill['net']
    scaled = None
    if earlier and price and not bill['terms_id']:
        scaled = invoicing.share_of_month(price, bill['total_lessons'], earlier)
        net = invoicing.rounded(Decimal(scaled) * bill['eligible_lessons'] / bill['total_lessons'])
    return {'price': price, 'net': net, 'scaled': scaled, 'earlier': earlier, 'discount': bill['discount'],
        'lessons': bill['eligible_lessons'], 'of': bill['total_lessons'] + (earlier if scaled is not None else 0),
        'fingerprint': services.digest(bill)}


def collect(month):
    """(bills, free, held). Held ones wait for the administrator and do not stop the others."""
    start, end = invoicing.month_dates(month)
    enrollments = list(Enrollment.objects.filter(join_date__lte=end).filter(Q(leave_date__isnull=True) | Q(leave_date__gte=start))
        .exclude(invoice__billing_month=month).select_related('student', 'group').order_by('group__name', 'student__full_name', 'pk'))
    with_lessons = set(LessonSession.objects.filter(local_date__range=(start, end), makeup_for__isnull=True,
        billing_superseded=False).values_list('group_id', flat=True))
    timetables, bills, free, held = {}, [], [], []
    for enrollment in enrollments:
        group = enrollment.group
        # A closed group's last month is billed until the day it closed, and nothing after that (D72).
        if group.status in (Group.Status.COMPLETED, Group.Status.ARCHIVED) and (
                group.pk not in with_lessons or enrollment.leave_date is None):
            continue
        row = {'enrollment': enrollment, 'student': enrollment.student, 'group': group}
        if group.pk not in with_lessons:
            held.append({**row, 'reason': 'Bu oyga dars jadvali tuzilmagan.'})
            continue
        if group.pk not in timetables:
            timetables[group.pk] = _timetable(group, month)
        try:
            row.update(_bill(enrollment, month, timetables[group.pk]))
        except ValidationError as exc:
            held.append({**row, 'reason': ' '.join(exc.messages)})
            continue
        (bills if row['net'] else free).append(row)
    credit = open_payments({row['student'].pk for row in bills})
    for row in bills:  # money paid ahead goes onto the pupil's own bill, oldest first
        row['credit'], left = [], row['net']
        payments = credit.get(row['student'].pk, [])
        while payments and left:
            payment, amount = payments.pop(0)
            part = min(amount, left)
            row['credit'].append((payment, part))
            left -= part
            if amount > part:
                payments.insert(0, (payment, amount - part))
        row['from_credit'] = row['net'] - left
    return bills, free, held


def mark(month, due, bills):
    return services.digest([str(month), str(due), [[str(row['enrollment'].pk), row['net'], row['credit'], row['fingerprint']] for row in bills]])


def due_day(month, today):
    """The month's bill is owed from its first day, never from a day already gone."""
    return max(month, today)


@transaction.atomic
def issue(*, actor, month, shown):
    """How many bills were saved. All of the shown ones or none."""
    actor = _actor(actor)
    due = due_day(month, timezone.localdate())
    bills = collect(month)[0]
    if not bills or mark(month, due, bills) != shown:
        raise Conflict('Ma’lumot shu orada o‘zgargan.')
    # One order for everybody, so two administrators wait for each other instead of blocking.
    for row in sorted(bills, key=lambda row: (str(row['group'].pk), str(row['student'].pk))):
        enrollment, fingerprint = row['enrollment'], row['fingerprint']
        if row['scaled'] is not None:
            services.create_terms(actor=actor, enrollment_id=enrollment.pk, start_month=month, end_month=month,
                monthly_price=row['scaled'], discount_kind='none', discount_value=0, reason=REASON.format(row['earlier']), key=uuid4())
            fingerprint = invoicing.preview(actor=actor, enrollment_id=enrollment.pk, month=month)['fingerprint']
        invoice = invoicing.issue_invoice(actor=actor, enrollment_id=enrollment.pk, month=month, due_date=due,
            fingerprint=fingerprint, key=uuid4())
        if invoice.net != row['net']:
            raise Conflict('Hisob ko‘rsatilganidan boshqa chiqdi.')
        for payment, amount in row['credit']:
            services.allocate_credit(actor=actor, payment_id=payment, invoice_id=invoice.pk, amount=amount, key=uuid4())
    return len(bills)


def _by_group(bills):
    groups = {}
    for row in bills:
        item = groups.setdefault(row['group'].pk, {'group': row['group'], 'rows': [], 'total': 0, 'special': 0})
        row['special'] = row['lessons'] != row['of'] or bool(row['discount'])
        item['rows'].append(row)
        item['total'] += row['net']
        item['special'] += row['special']
    return list(groups.values())


@management_required
@require_http_methods(['GET', 'POST'])
def page(request):
    today = timezone.localdate()
    choices = months(today)
    try:
        month = date.fromisoformat((request.POST if request.method == 'POST' else request.GET).get('month', ''))
    except ValueError:
        month = choices[1]
    if month not in choices:
        month = choices[1]
    status = 200
    if request.method == 'POST':
        try:
            count = issue(actor=request.user, month=month, shown=request.POST.get('shown'))
        except (ValidationError, IntegrityError, Conflict):
            status = 409
        else:
            messages.success(request, f'{count} ta hisob chiqarildi.')
            return redirect(reverse('billing:index') + '?tab=invoices')
    bills, free, held = collect(month)
    due = due_day(month, today)
    reasons = Counter((row['group'], row['reason']) for row in held)
    return render(request, 'billing/month.html', {'month': month, 'months': choices, 'due': due, 'changed': status == 409,
        'groups': _by_group(bills), 'count': len(bills), 'total': sum(row['net'] for row in bills),
        'from_credit': sum(row['from_credit'] for row in bills), 'free': free, 'mark': mark(month, due, bills),
        'held': [{'group': group, 'reason': reason, 'count': number,
            'names': [row['student'].full_name for row in held if (row['group'], row['reason']) == (group, reason)]}
            for (group, reason), number in reasons.items()],
        'done': Invoice.objects.filter(billing_month=month).count()}, status=status)
