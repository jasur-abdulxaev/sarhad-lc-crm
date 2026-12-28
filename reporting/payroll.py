from collections import defaultdict
from contextvars import ContextVar
from datetime import timedelta
from decimal import Decimal
from cloudflare.compat import advisory_lock
from fractions import Fraction
from uuid import UUID, uuid5

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, Max, Min, OuterRef, Q, Sum
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import AuditEvent, LessonSession, Student
from academics.services import _actor, _version
from billing import services as billing
from billing.models import Allocation, AllocationReversal, InvoiceAdjustment
from .models import CashEntry, PayrollLine, PayrollPosition, PayrollSource, SalaryAgreement

_batch_lookup = ContextVar('payroll_batch_lookup', default=None)


def lock_reporting(actor):
    actor = _actor(actor)
    advisory_lock(73420601)
    return actor


@transaction.atomic
def create_agreement(*, actor, teacher_id, percentage, start_date, end_date, reason, key):
    actor = lock_reporting(actor)
    payload = dict(teacher_id=str(teacher_id), percentage=str(percentage), start_date=start_date, end_date=end_date, reason=reason)
    key, result = billing.request_result(actor, 'salary-agreement', key, payload, SalaryAgreement)
    if result:
        return result
    if not User.objects.filter(pk=teacher_id, role='TEACHER').exists() or not reason.strip():
        raise ValidationError('Teacher va sabab kerak.')
    if actor.role != User.Role.SUPERADMIN and SalaryAgreement.objects.filter(teacher=teacher_id).exists():
        raise PermissionDenied  # D63: the administrator enters the rate once, only the owner changes it
    agreement = SalaryAgreement(teacher_id=teacher_id, percentage=percentage, start_date=start_date,
        end_date=end_date, actor=actor, reason=reason)
    agreement.full_clean()
    agreement.save()
    return billing.finish(actor, 'salary-agreement', key, payload, agreement, reason)


@transaction.atomic
def close_agreement(*, actor, agreement_id, end_date, expected_version, reason, key):
    actor = lock_reporting(actor)
    if actor.role != User.Role.SUPERADMIN:
        raise PermissionDenied
    payload = dict(agreement_id=str(agreement_id), end_date=end_date, expected_version=expected_version, reason=reason)
    key, result = billing.request_result(actor, 'salary-close', key, payload, SalaryAgreement)
    if result:
        return result
    agreement = SalaryAgreement.objects.get(pk=agreement_id)
    _version(agreement, expected_version)
    before = {'end_date': str(agreement.end_date) if agreement.end_date else None, 'version': agreement.version}
    if (not reason.strip() or end_date < tashkent_today() or end_date < agreement.start_date
            or (agreement.end_date and end_date > agreement.end_date)):
        raise ValidationError('Sabab va bugungi/kelajakdagi to‘g‘ri yakun sanasi kerak. Foiz va tarix o‘zgarmaydi.')
    agreement.end_date = end_date
    agreement.version += 1
    agreement.full_clean()
    agreement.save(update_fields=['end_date', 'version', 'updated_at'])
    return billing.finish(actor, 'salary-close', key, payload, agreement, reason,
        changes={'before': before, 'after': {'end_date': str(end_date), 'version': agreement.version}})


@transaction.atomic
def set_rate(*, actor, teacher_id, percentage, key, start_date=None):
    """The teacher's percentage: the first one covers every lesson so far, a new one starts after today (D63)."""
    actor, key, today = lock_reporting(actor), UUID(str(key)), tashkent_today()
    last = SalaryAgreement.objects.filter(teacher=teacher_id).order_by('-start_date').first()
    if last is None:
        first = LessonSession.objects.filter(teacher=teacher_id).aggregate(day=Min('local_date'))['day']
        start, reason = min(first or today, today.replace(day=1)), 'Birinchi foiz'
    else:
        if actor.role != User.Role.SUPERADMIN:
            raise PermissionDenied
        if last.percentage == percentage and last.end_date is None:
            return last  # nothing to change, also when the button was pressed twice
        start, reason = start_date, 'Egasi foizni o‘zgartirdi'
        earliest = max(today, last.start_date) + timedelta(days=1)
        if start is None or start < earliest:
            raise ValidationError({'start_date': f'Yangi foiz {earliest:%d.%m.%Y} yoki undan keyin boshlanadi.'})
        if last.end_date is None or last.end_date >= start:
            close_agreement(actor=actor, agreement_id=last.pk, end_date=start - timedelta(days=1), expected_version=last.version,
                reason=reason, key=uuid5(key, 'close'))
    return create_agreement(actor=actor, teacher_id=teacher_id, percentage=percentage, start_date=start, end_date=None,
        reason=reason, key=uuid5(key, 'rate'))


def current_rates(teacher_ids):
    """{teacher: agreement of today, with .following when the owner has already planned the next one}"""
    today, result = tashkent_today(), {}
    for row in SalaryAgreement.objects.filter(teacher__in=teacher_ids).filter(
            Q(end_date__isnull=True) | Q(end_date__gte=today)).order_by('start_date'):
        if row.teacher_id in result:
            result[row.teacher_id].following = row
        else:
            result[row.teacher_id] = row
    return result


def weights_for(calculation):
    """A lesson without an agreed percentage gives its teacher nothing yet and holds nobody else's pay (D74).

    Entering the percentage is a source of its own, and it brings the missing share.
    """
    ids = calculation.get('eligible_ids')
    if ids is None:
        raise ValidationError('Invoice dars snapshoti yo‘q; payrollni qo‘lda tekshirish kerak.')
    lookup = _batch_lookup.get()
    if any(key not in lookup['lessons'] for key in ids):
        raise ValidationError('Payroll dars tarixi to‘liq emas.')
    result = []
    for lesson_id in ids:
        teacher_id, day = lookup['lessons'][lesson_id]
        agreement = next((item for item in lookup['agreements'].get(teacher_id, [])
            if item.start_date <= day and (item.end_date is None or item.end_date >= day)), None)
        result.append({'lesson': lesson_id, 'teacher': str(teacher_id), 'rate': str(agreement.percentage) if agreement else '0',
            'agreement': str(agreement.pk) if agreement else ''})
    return result


def shares_for(base, weights):
    if not base:
        return {}
    if not weights:
        raise ValidationError('Ajratilgan tushum bor, lekin pullik dars snapshoti yo‘q.')
    raw = defaultdict(Fraction)
    for weight in weights:
        raw[weight['teacher']] += Fraction(base) * Fraction(Decimal(weight['rate'])) / (100 * len(weights))
    shares = {teacher: value.numerator // value.denominator for teacher, value in raw.items()}
    exact = sum(raw.values(), Fraction())
    target = (2 * exact.numerator + exact.denominator) // (2 * exact.denominator)
    for teacher in sorted(raw, key=lambda teacher: (-(raw[teacher] - shares[teacher]), teacher))[:target - sum(shares.values())]:
        shares[teacher] += 1
    return {teacher: value for teacher, value in shares.items() if value}


def set_position(source, position, remaining, weights):
    target = shares_for(remaining, weights)
    for teacher in sorted(set(position.shares) | set(target)):
        delta = target.get(teacher, 0) - position.shares.get(teacher, 0)
        if delta:
            PayrollLine.objects.create(source=source, allocation_id=position.allocation_id, teacher_id=teacher, amount=delta)
    position.remaining, position.weights, position.shares = remaining, weights, target
    position.save()


def sync_locked(actor):
    # Existing billing writers also lock Student. Stable order and cutoff keep
    # multi-query event collection consistent while new writes wait.
    list(Student.objects.select_for_update().order_by('pk').values_list('pk', flat=True))
    cutoff = timezone.now()
    agreements = defaultdict(list)
    for agreement in SalaryAgreement.objects.all():
        agreements[agreement.teacher_id].append(agreement)
    allocations, _, reprices = (rows.filter(created_at__lte=cutoff) for rows in _new_money().values())
    lessons = LessonSession.objects.all()
    if not _new_policies():  # a new percentage may touch any lesson, a payment only its own group's
        lessons = lessons.filter(Q(group__in=allocations.values('invoice__enrollment__group'))
            | Q(group__in=reprices.values('invoice__enrollment__group')))
    token = _batch_lookup.set({'agreements': agreements,
        'lessons': {str(pk): (teacher, day) for pk, teacher, day in lessons.values_list('pk', 'teacher', 'local_date')}})
    try:
        return sync_events(actor, cutoff)
    finally:
        _batch_lookup.reset(token)


def _new_money():
    """What has no payroll source yet. The database picks it, so the work does not grow with the history."""
    rows = {'allocation': Allocation.objects.all(), 'reversal': AllocationReversal.objects.all(),
        'reprice': InvoiceAdjustment.objects.exclude(calculation={})}
    return {kind: query.exclude(Exists(PayrollSource.objects.filter(kind=kind, source_id=OuterRef('pk'))))
        for kind, query in rows.items()}


def _new_policies():
    done = set(PayrollSource.objects.filter(kind='policy').values_list('source_id', flat=True))
    return [(key, row) for row in SalaryAgreement.objects.all() if (key := uuid5(row.pk, str(row.version))) not in done]


def sync_events(actor, cutoff):
    allocations, reversals, reprices = (rows.filter(created_at__lte=cutoff) for rows in _new_money().values())
    amendments = defaultdict(list)
    for adjustment in InvoiceAdjustment.objects.filter(created_at__lte=cutoff, invoice__in=allocations.values('invoice')).exclude(
            calculation={}).order_by('-created_at'):
        amendments[adjustment.invoice_id].append(adjustment)
    events = [(row.created_at, 0, 'allocation', row.pk, row) for row in allocations.select_related('invoice')]
    events += [(row.created_at, 1, 'reversal', row.pk, row) for row in reversals.select_related('refund', 'adjustment')]
    events += [(row.last or row.created_at, 2, 'reprice', row.pk, row) for row in reprices.annotate(last=Max('reversals__created_at'))]
    events += [(row.updated_at, 3, 'policy', key, row) for key, row in _new_policies() if row.created_at <= cutoff]
    count = 0
    for _, _, kind, source_id, obj in sorted(events, key=lambda item: (item[0], item[1], str(item[3]))):
        if kind == 'allocation' and obj.effective_at is None:
            raise ValidationError('Allocation sanasining tasdiqlangan manbasi yo‘q; importni tekshiring.')
        effective = obj.effective_at if kind == 'allocation' else (
            obj.refund.paid_at if kind == 'reversal' and obj.refund_id else obj.created_at)
        if kind == 'policy':
            effective = obj.updated_at
        updates = []
        if kind == 'allocation':
            calculation = obj.invoice.calculation
            amendment = next((row for row in amendments[obj.invoice_id] if row.created_at < obj.created_at), None)
            if amendment:
                calculation = amendment.calculation
            weights = weights_for(calculation)
            position = PayrollPosition(allocation=obj, remaining=0, weights=[], shares={})
            updates.append((position, obj.amount, weights))
        elif kind == 'reversal':
            position = PayrollPosition.objects.get(allocation_id=obj.allocation_id)
            if position.remaining < obj.amount:
                raise ValidationError('Payroll allocation qoldig‘i manbaga mos emas.')
            updates.append((position, position.remaining - obj.amount, position.weights))
        elif kind == 'reprice':
            for position in PayrollPosition.objects.filter(allocation__invoice_id=obj.invoice_id):
                updates.append((position, position.remaining, weights_for(obj.calculation)))
        elif kind == 'policy':
            for position in PayrollPosition.objects.filter(remaining__gt=0):
                if all(weight['teacher'] != str(obj.teacher_id) for weight in position.weights):
                    continue
                weights = weights_for({'eligible_ids': [weight['lesson'] for weight in position.weights]})
                if weights != position.weights:
                    updates.append((position, position.remaining, weights))
        details = [{'allocation': str(position.allocation_id), 'before': position.shares,
            'after': shares_for(remaining, weights), 'remaining': remaining, 'weights': weights}
            for position, remaining, weights in updates]
        source = PayrollSource.objects.create(kind=kind, source_id=source_id, effective_at=effective,
            actor=actor, reason='Manba bo‘yicha payroll hisoblash', details={'positions': details})
        for position, remaining, weights in updates:
            set_position(source, position, remaining, weights)
        count += 1
    AuditEvent.objects.create(actor=actor, action='payroll.sync', entity='payrollsource',
        entity_id=actor.pk, changes={'new_sources': count})
    return count


@transaction.atomic
def sync_payroll(*, actor):
    return sync_locked(lock_reporting(actor))


def pending_sources():
    return sum(rows.count() for rows in _new_money().values()) + len(_new_policies())


@transaction.atomic
def manual_correction(*, actor, teacher_id, amount, reason, key):
    actor = lock_reporting(actor)
    payload = dict(teacher_id=str(teacher_id), amount=amount, reason=reason)
    key, result = billing.request_result(actor, 'payroll-correction', key, payload, PayrollSource)
    if result:
        return result
    billing.whole(amount, signed=True)
    if not reason.strip() or len(reason) > 300 or not User.objects.filter(pk=teacher_id, role='TEACHER').exists():
        raise ValidationError('Teacher va sabab kerak.')
    source = PayrollSource.objects.create(kind='manual', source_id=uuid5(actor.pk, str(key)), effective_at=timezone.now(),
        actor=actor, reason=reason, details={'teacher': str(teacher_id), 'amount': amount})
    PayrollLine.objects.create(source=source, teacher_id=teacher_id, amount=amount)
    return billing.finish(actor, 'payroll-correction', key, payload, source, reason)


def payable(teacher_id, at):
    accrual = PayrollLine.objects.filter(teacher_id=teacher_id, source__effective_at__lte=at).aggregate(value=Sum('amount'))['value'] or 0
    paid = CashEntry.objects.filter(kind='payout', teacher_id=teacher_id, paid_at__lte=at).aggregate(value=Sum('amount'))['value'] or 0
    return accrual - paid


@transaction.atomic
def record_cash(*, actor, kind, amount, paid_at, category, reason, key, teacher_id=None):
    actor = lock_reporting(actor)
    payload = dict(kind=kind, amount=amount, paid_at=paid_at, category=category, reason=reason,
        teacher_id=str(teacher_id) if teacher_id else None)
    key, result = billing.request_result(actor, 'cash-entry', key, payload, CashEntry)
    if result:
        return result
    billing.whole(amount)
    billing.instant(paid_at)
    if not reason.strip() or len(reason) > 300 or not category.strip() or len(category) > 100:
        raise ValidationError('Kategoriya va sabab kerak.')
    if kind not in ('expense', 'payout') or (kind == 'expense' and teacher_id):
        raise ValidationError('Xarajat turi noto‘g‘ri.')
    if kind == 'payout':
        if not User.objects.filter(pk=teacher_id, role='TEACHER').exists():
            raise ValidationError('Teacher kerak.')
        sync_locked(actor)
        # Also as of now: an earlier date must not hide a payout that was already made after it.
        if amount > min(payable(teacher_id, paid_at), payable(teacher_id, timezone.now())):
            raise ValidationError('Hisoblangan, hali to‘lanmagan maosh yetarli emas.')
    entry = CashEntry.objects.create(kind=kind, teacher_id=teacher_id, amount=amount, paid_at=paid_at,
        category=category, reason=reason, actor=actor)
    return billing.finish(actor, 'cash-entry', key, payload, entry, reason)


@transaction.atomic
def reverse_cash(*, actor, entry_id, paid_at, reason, key):
    actor = lock_reporting(actor)
    payload = dict(entry_id=str(entry_id), paid_at=paid_at, reason=reason)
    key, result = billing.request_result(actor, 'cash-reversal', key, payload, CashEntry)
    if result:
        return result
    billing.instant(paid_at)
    original = CashEntry.objects.get(pk=entry_id)
    if (original.amount <= 0 or paid_at < original.paid_at or not reason.strip() or len(reason) > 300
            or CashEntry.objects.filter(reversal_of=original).exists()):
        raise ValidationError('Faqat qaytarilmagan chiqimni sabab bilan, asl sanadan keyin qaytarish mumkin.')
    entry = CashEntry.objects.create(kind=original.kind, teacher_id=original.teacher_id,
        amount=-original.amount, category=original.category, paid_at=paid_at, reason=reason, actor=actor, reversal_of=original)
    return billing.finish(actor, 'cash-reversal', key, payload, entry, reason)
