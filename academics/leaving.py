"""A pupil leaves or a group closes (D72): the lessons to come, the memberships and the bills end together."""
from datetime import timedelta
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, ProtectedError, Q
from django.utils import timezone

from .models import AuditEvent, Group, LessonSession, SessionRoster, Student

CLOSED = (Group.Status.COMPLETED, Group.Status.ARCHIVED)


def lock_groups(student_id):
    """Before the pupil's row: bills, coins and enrollments lock the group first too."""
    list(Group.objects.select_for_update().filter(pk__in=Group.objects.filter(
        enrollments__student=student_id).values('pk')).order_by('pk').values_list('pk', flat=True))


def drop_lessons(enrollment, first, last=None):
    """Take the pupil off the lessons to come that have no result yet."""
    from .services import _bump_roster_versions, _future_sessions
    unused = SessionRoster.objects.filter(session_id__in=_future_sessions(enrollment.group_id, first, last),
        student_id=enrollment.student_id, mark=SessionRoster.Mark.UNMARKED, grade__isnull=True, exam_score__isnull=True)
    changed = list(unused.values_list('session_id', flat=True))
    unused.delete()
    _bump_roster_versions(changed)


def lower_bills(actor, enrollment, reason, studied=True):
    """Bills already issued go down to the lessons until the last day. Returns [(invoice, before, after)].

    `after` is None when the bill was changed by hand or its price is another one now: a person has to look at it.
    Money already paid above the new sum becomes the pupil's free money.
    """
    from billing import services as billing
    from billing.invoicing import calculate
    from billing.models import Invoice
    last, result = enrollment.leave_date, []
    for invoice in Invoice.objects.filter(enrollment=enrollment, billing_month__gte=last.replace(day=1)).order_by('billing_month'):
        before = billing.invoice_state(invoice)['obligation']
        amendments = list(invoice.adjustments.order_by('created_at'))
        base = next((row.calculation for row in reversed(amendments) if row.calculation), invoice.calculation)
        if not before:
            continue
        if any(not row.calculation for row in amendments):
            result.append((invoice, before, None))
            continue
        if studied and invoice.billing_month <= last:
            try:
                bill = calculate(enrollment, invoice.billing_month)
            except ValidationError:
                bill = None
            if bill is None or any(bill[key] != base.get(key) for key in ('monthly_price', 'discount_kind', 'discount_value')):
                result.append((invoice, before, None))
                continue
        else:
            bill = {**base, 'eligible_ids': [], 'eligible_lessons': 0, 'gross': 0, 'discount': 0, 'net': 0, 'leave_date': str(last)}
        if bill['net'] < before:
            billing.adjust_invoice(actor=actor, invoice_id=invoice.pk, amount=bill['net'] - before, reason=reason, key=uuid4(), calculation=bill)
            result.append((invoice, before, bill['net']))
    return result


def _end(actor, enrollment, day, reason):
    """The group and the pupil are locked by the caller."""
    from .services import _audit, _safe
    before = _safe(enrollment)
    future = enrollment.join_date > day
    drop_lessons(enrollment, enrollment.join_date if future else day + timedelta(days=1), enrollment.leave_date)
    if future:  # never came to a lesson, so there is no history to keep, unless money is tied to it
        try:
            with transaction.atomic():
                pk = enrollment.pk
                enrollment.delete()
        except ProtectedError:
            pass
        else:
            enrollment.pk = pk
            _audit(actor, enrollment, 'enrollment.removed', [], reason, before=before)
            return []
    enrollment.leave_date = enrollment.join_date if future else day
    enrollment.version += 1
    enrollment.full_clean()
    enrollment.save()
    _audit(actor, enrollment, 'period.closed', ['leave_date'], reason, before=before)
    return lower_bills(actor, enrollment, reason, studied=not future)


def _open(rows, day):
    return list(rows.select_for_update(of=('self',)).select_related('group').filter(
        Q(leave_date__isnull=True) | Q(leave_date__gt=day)).order_by('student_id', 'group_id'))


def leave(actor, student, reason):
    """The pupil is gone: today is the last day in every group."""
    day = timezone.localdate()
    return [row for enrollment in _open(student.enrollments, day) for row in _end(actor, enrollment, day, reason)]


def close_group(actor, group, reason):
    """No lesson, room or bill is kept for a group that is over. Lessons already held stay."""
    day = timezone.localdate()
    list(Student.objects.select_for_update().filter(pk__in=group.enrollments.values('student')).order_by('pk').values_list('pk', flat=True))
    bills = [row for enrollment in _open(group.enrollments, day) for row in _end(actor, enrollment, day, reason)]
    cancelled = LessonSession.objects.filter(group=group, status='scheduled', local_date__gt=day).update(
        status='cancelled', version=F('version') + 1, updated_at=timezone.now())
    if cancelled:
        AuditEvent.objects.create(actor=actor, action='group.closed', entity='group', entity_id=group.pk, reason=reason,
            changes={'cancelled_lessons': cancelled, 'bills': len(bills)})
    return bills
