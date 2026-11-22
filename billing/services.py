import hashlib
import json
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from academics.models import AuditEvent, Enrollment, Student
from academics.services import Conflict, _actor
from .models import Allocation, AllocationReversal, BillingTerms, EnrollmentFreeze, IdempotencyRecord, Invoice, InvoiceAdjustment, Payment, Refund

MAX_MONEY = 10**12


def whole(value, *, signed=False):
    if type(value) is not int or abs(value) > MAX_MONEY or (value == 0 if signed else value <= 0):
        raise ValidationError('Summa musbat butun so‘m va 1 trilliondan oshmagan bo‘lsin.' if not signed else 'Tuzatish summasi nol bo‘lmagan butun so‘m bo‘lsin.')
    return value


def total(qs):
    return qs.aggregate(value=Sum('amount'))['value'] or 0


def allocated(payment):
    return total(payment.allocations.all()) - total(AllocationReversal.objects.filter(allocation__payment=payment))


def available(payment):
    return payment.amount - total(payment.refunds.all()) - allocated(payment)


def invoice_state(invoice):
    obligation = invoice.net + total(invoice.adjustments.all())
    paid = total(invoice.allocations.all()) - total(AllocationReversal.objects.filter(allocation__invoice=invoice))
    debt = max(0, obligation - paid)
    state = 'paid' if debt == 0 else ('partial' if paid else 'unpaid')
    if debt and invoice.due_date and invoice.due_date < timezone.localdate():
        state = 'overdue'
    return {'obligation': obligation, 'paid': paid, 'debt': debt, 'status': state}


def digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str, separators=(',', ':')).encode()).hexdigest()


def request_result(actor, operation, key, payload, model):
    try:
        key = UUID(str(key))
    except (ValueError, TypeError, AttributeError):
        raise ValidationError('Amal kaliti noto‘g‘ri.') from None
    record = IdempotencyRecord.objects.filter(actor=actor, operation=operation, key=key).first()
    if record:
        if record.payload_hash != digest(payload):
            raise Conflict('Bu kalit boshqa ma’lumot bilan ishlatilgan. Sahifani yangilang.')
        return key, model.objects.get(pk=record.result_id)
    return key, None


def finish(actor, operation, key, payload, obj, reason='', changes=None):
    IdempotencyRecord.objects.create(actor=actor, operation=operation, key=key,
        payload_hash=digest(payload), result_id=obj.pk)
    AuditEvent.objects.create(actor=actor, action='billing.' + operation, entity=obj._meta.model_name,
        entity_id=obj.pk, changes=changes or {'amount': getattr(obj, 'amount', None)}, reason=reason)
    return obj


def instant(value):
    if not isinstance(value, datetime) or timezone.is_naive(value) or value > timezone.now():
        raise ValidationError('Kelajak bo‘lmagan, timezone bilan to‘lov sanasi kerak.')


@transaction.atomic
def receive_payment(*, actor, student_id, amount, method, received_at, key, reference='', invoice_id=None):
    actor = _actor(actor)
    payload = dict(student_id=str(student_id), amount=amount, method=method,
        received_at=received_at, reference=reference, invoice_id=str(invoice_id) if invoice_id else None)
    key, result = request_result(actor, 'payment', key, payload, Payment)
    if result:
        return result
    whole(amount)
    instant(received_at)
    if method not in Payment.Method.values or len(reference) > 200:
        raise ValidationError('To‘lov usuli yoki izoh noto‘g‘ri.')
    student = Student.objects.select_for_update().get(pk=student_id)
    payment = Payment.objects.create(student=student, amount=amount, method=method,
        received_at=received_at, reference=reference, actor=actor)
    if invoice_id:
        invoice = Invoice.objects.get(pk=invoice_id)
        if invoice.enrollment.student_id != student.pk:
            raise ValidationError('To‘lov va invoice o‘quvchisi bir xil bo‘lsin.')
        amount_to_allocate = min(amount, invoice_state(invoice)['debt'])
        if amount_to_allocate:
            Allocation.objects.create(payment=payment, invoice=invoice, amount=amount_to_allocate, actor=actor, effective_at=received_at)
    return finish(actor, 'payment', key, payload, payment)


@transaction.atomic
def allocate_credit(*, actor, payment_id, invoice_id, amount, key):
    actor = _actor(actor)
    payload = dict(payment_id=str(payment_id), invoice_id=str(invoice_id), amount=amount)
    key, result = request_result(actor, 'allocate', key, payload, Allocation)
    if result:
        return result
    whole(amount)
    payment = Payment.objects.get(pk=payment_id)
    Student.objects.select_for_update().get(pk=payment.student_id)
    invoice = Invoice.objects.get(pk=invoice_id)
    if (invoice.enrollment.student_id != payment.student_id or amount > available(payment)
            or amount > invoice_state(invoice)['debt']):
        raise ValidationError('O‘quvchi mos emas, bo‘sh to‘lov yoki invoice qarzi yetarli emas.')
    allocation = Allocation.objects.create(payment=payment, invoice=invoice, amount=amount, actor=actor, effective_at=timezone.now())
    return finish(actor, 'allocate', key, payload, allocation)


@transaction.atomic
def refund_payment(*, actor, payment_id, amount, paid_at, reason, key):
    actor = _actor(actor)
    payload = dict(payment_id=str(payment_id), amount=amount, paid_at=paid_at, reason=reason)
    key, result = request_result(actor, 'refund', key, payload, Refund)
    if result:
        return result
    whole(amount)
    instant(paid_at)
    if not reason.strip() or len(reason) > 300:
        raise ValidationError('Qaytarish sababi kerak (300 belgigacha).')
    payment = Payment.objects.get(pk=payment_id)
    Student.objects.select_for_update().get(pk=payment.student_id)
    if paid_at < payment.received_at or amount > payment.amount - total(payment.refunds.all()):
        raise ValidationError('Qaytarish receipt sanasidan oldin yoki qolgan summadan katta bo‘lolmaydi.')
    allocations = payment.allocations.all()
    later_allocations = allocations.filter(
        Q(effective_at__gt=paid_at) | Q(effective_at__isnull=True, created_at__gt=paid_at))
    later_adjustments = AllocationReversal.objects.filter(allocation__payment=payment, adjustment__created_at__gt=paid_at)
    if later_allocations.exists() or payment.refunds.filter(paid_at__gt=paid_at).exists() or later_adjustments.exists():
        raise ValidationError('Qaytarish vaqti shu to‘lovning oxirgi ajratma, tuzatish yoki qaytarishidan oldin bo‘lolmaydi.')
    release = max(0, amount - available(payment))
    refund = Refund.objects.create(payment=payment, amount=amount, paid_at=paid_at, reason=reason, actor=actor)
    for allocation in allocations.order_by('-created_at', '-pk'):
        remaining = allocation.amount - total(allocation.reversals.all())
        part = min(release, remaining)
        if part:
            AllocationReversal.objects.create(allocation=allocation, refund=refund, amount=part)
            release -= part
        if not release:
            break
    if release:
        raise ValidationError('Allocation tarixi mos emas; qaytarish bekor qilindi.')
    return finish(actor, 'refund', key, payload, refund, reason)


@transaction.atomic
def adjust_invoice(*, actor, invoice_id, amount, reason, key, calculation=None):
    actor = _actor(actor)
    payload = dict(invoice_id=str(invoice_id), amount=amount, reason=reason, calculation=calculation)
    key, result = request_result(actor, 'adjust', key, payload, InvoiceAdjustment)
    if result:
        return result
    whole(amount, signed=True)
    if not reason.strip() or len(reason) > 300:
        raise ValidationError('Tuzatish sababi kerak (300 belgigacha).')
    invoice = Invoice.objects.get(pk=invoice_id)
    Student.objects.select_for_update().get(pk=invoice.enrollment.student_id)
    state = invoice_state(invoice)
    if state['obligation'] + amount < 0:
        raise ValidationError('Invoice majburiyati manfiy bo‘lolmaydi.')
    adjustment = InvoiceAdjustment.objects.create(invoice=invoice, amount=amount, reason=reason,
        actor=actor, calculation=calculation or {})
    release = max(0, state['paid'] - state['obligation'] - amount)
    for allocation in invoice.allocations.order_by('-created_at', '-pk'):
        part = min(release, allocation.amount - total(allocation.reversals.all()))
        if part:
            AllocationReversal.objects.create(allocation=allocation, adjustment=adjustment, amount=part)
            release -= part
        if not release:
            break
    return finish(actor, 'adjust', key, payload, adjustment, reason,
        changes={'amount': amount, 'before': state, 'after': invoice_state(invoice)})


@transaction.atomic
def freeze_enrollment(*, actor, enrollment_id, start_date, end_date, reason, key):
    actor = _actor(actor)
    payload = dict(enrollment_id=str(enrollment_id), start_date=start_date, end_date=end_date, reason=reason)
    key, result = request_result(actor, 'freeze', key, payload, EnrollmentFreeze)
    if result:
        return result
    enrollment = Enrollment.objects.select_for_update().get(pk=enrollment_id)
    if (not reason.strip() or start_date < enrollment.join_date
            or (enrollment.leave_date and end_date > enrollment.leave_date)):
        raise ValidationError('Muzlatish sababi va enrollment ichidagi sana oralig‘i kerak.')
    freeze = EnrollmentFreeze(enrollment=enrollment, start_date=start_date, end_date=end_date, reason=reason, actor=actor)
    freeze.full_clean()
    freeze.save()
    return finish(actor, 'freeze', key, payload, freeze, reason)


@transaction.atomic
def cancel_freeze(*, actor, freeze_id, expected_version, reason, key):
    actor = _actor(actor)
    payload = dict(freeze_id=str(freeze_id), expected_version=expected_version, reason=reason)
    key, result = request_result(actor, 'unfreeze', key, payload, EnrollmentFreeze)
    if result:
        return result
    enrollment_id = EnrollmentFreeze.objects.values_list('enrollment_id', flat=True).get(pk=freeze_id)
    Enrollment.objects.select_for_update().get(pk=enrollment_id)
    freeze = EnrollmentFreeze.objects.select_for_update().get(pk=freeze_id)
    if not freeze.is_active or freeze.version != expected_version:
        raise Conflict('Muzlatish holati o‘zgargan.')
    if not reason.strip() or len(reason) > 300:
        raise ValidationError('Bekor qilish sababi kerak.')
    freeze.is_active = False
    freeze.version += 1
    freeze.save(update_fields=['is_active', 'version', 'updated_at'])
    return finish(actor, 'unfreeze', key, payload, freeze, reason)


@transaction.atomic
def create_terms(*, actor, enrollment_id, start_month, end_month, monthly_price,
                 discount_kind, discount_value, reason, key, replace_id=None, expected_version=None):
    actor = _actor(actor)
    payload = dict(enrollment_id=str(enrollment_id), start_month=start_month, end_month=end_month,
        monthly_price=monthly_price, discount_kind=discount_kind, discount_value=str(discount_value), reason=reason,
        replace_id=str(replace_id) if replace_id else None, expected_version=expected_version)
    key, result = request_result(actor, 'terms', key, payload, BillingTerms)
    if result:
        return result
    Enrollment.objects.select_for_update().get(pk=enrollment_id)
    if replace_id:
        previous = BillingTerms.objects.get(pk=replace_id, enrollment_id=enrollment_id)
        if not previous.is_active or previous.version != expected_version:
            raise Conflict('Tarif o‘zgargan. Yangilab qayta urinib ko‘ring.')
        previous.is_active = False
        previous.version += 1
        previous.save(update_fields=['is_active', 'version', 'updated_at'])
    if not reason.strip() or type(monthly_price) is not int or not 0 <= monthly_price <= MAX_MONEY:
        raise ValidationError('Sabab va to‘g‘ri tarif kerak.')
    try:
        value = Decimal(str(discount_value))
    except Exception:
        raise ValidationError('Chegirma qiymati noto‘g‘ri.') from None
    if not value.is_finite() or (discount_kind == 'fixed' and (value != value.to_integral_value() or value > monthly_price)):
        raise ValidationError('Qat’iy chegirma butun so‘mda va tarifdan oshmagan bo‘lsin.')
    if BillingTerms.objects.filter(enrollment_id=enrollment_id, is_active=True, start_month__lte=end_month, end_month__gte=start_month).exists():
        raise ValidationError('Bu oylar uchun tarif/chegirma mavjud; ustma-ust siyosat mumkin emas.')
    terms = BillingTerms(enrollment_id=enrollment_id, start_month=start_month, end_month=end_month,
        monthly_price=monthly_price, discount_kind=discount_kind, discount_value=value, reason=reason, actor=actor)
    terms.full_clean()
    terms.save()
    return finish(actor, 'terms', key, payload, terms, reason)
