from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Min

from academics.models import Enrollment, Group, LessonSchedule, LessonSession, Student
from academics.services import Conflict, _actor
from . import services
from .models import BillingTerms, EnrollmentFreeze, Invoice


def month_dates(month):
    if not isinstance(month, date) or month.day != 1:
        raise ValidationError('Hisob oyi oyning birinchi sanasi bo‘lsin.')
    return month, month.replace(day=monthrange(month.year, month.month)[1])


def rounded(value):
    return int(value.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def calculate(enrollment, month):
    start, end = month_dates(month)
    if enrollment.join_date > end or (enrollment.leave_date and enrollment.leave_date < start):
        raise ValidationError('O‘quvchi bu oy guruhda o‘qimagan.')
    # Makeup is charged once in the original lesson's month. Replaced schedule
    # slots are excluded; individual cancellations await makeup without a second fee.
    sessions = list(LessonSession.objects.filter(group_id=enrollment.group_id, local_date__range=(start, end),
        makeup_for__isnull=True, billing_superseded=False).order_by('local_date', 'pk').values('id', 'local_date'))
    if not sessions:
        raise ValidationError('Avval oyning to‘liq dars jadvalini yarating; nol darsdan hisob chiqarilmaydi.')
    terms = BillingTerms.objects.filter(enrollment=enrollment, is_active=True, start_month__lte=start, end_month__gte=start).first()
    price = terms.monthly_price if terms else (
        enrollment.price_override if enrollment.price_override is not None else enrollment.group.monthly_price)
    freezes = list(EnrollmentFreeze.objects.filter(enrollment=enrollment, is_active=True, start_date__lte=end,
        end_date__gte=start).order_by('start_date').values('id', 'start_date', 'end_date'))
    eligible = [row for row in sessions if row['local_date'] >= enrollment.join_date
        and (enrollment.leave_date is None or row['local_date'] <= enrollment.leave_date)
        and not any(freeze['start_date'] <= row['local_date'] <= freeze['end_date'] for freeze in freezes)]
    gross = rounded(Decimal(price) * len(eligible) / len(sessions))
    kind, value = (terms.discount_kind, terms.discount_value) if terms else ('none', Decimal(0))
    discount = rounded(Decimal(gross) * value / 100) if kind == 'percent' else int(value) if kind == 'fixed' else 0
    if discount > gross:
        raise ValidationError('Qat’iy chegirma shu oyning proratsiya summasidan oshmoqda; tarif siyosatini tekshiring.')
    calculation = {'version': 'lesson-proration-v1', 'monthly_price': price, 'total_lessons': len(sessions),
        'eligible_lessons': len(eligible), 'lesson_ids': [str(row['id']) for row in sessions],
        'eligible_ids': [str(row['id']) for row in eligible], 'join_date': str(enrollment.join_date),
        'leave_date': str(enrollment.leave_date) if enrollment.leave_date else None,
        'discount_kind': kind, 'discount_value': str(value), 'terms_id': str(terms.pk) if terms else None,
        'freezes': [{key: str(value) for key, value in freeze.items()} for freeze in freezes],
        'gross': gross, 'discount': discount, 'net': gross - discount,
        'rounding': 'final-half-up', 'makeup': 'original-month-once'}
    return calculation


def check_status(enrollment, month):
    start, end = month_dates(month)
    if enrollment.student.status == 'paused' and not enrollment.freezes.filter(
            is_active=True, start_date__lte=end, end_date__gte=start).exists():
        raise ValidationError('O‘quvchi tanaffusda. Avval muzlatish sanalarini kiriting.')
    if (enrollment.student.status in ('left', 'archived') and enrollment.leave_date is None
            and month >= timezone_month()):
        raise ValidationError('O‘quvchi ketgan. Avval guruhdan chiqqan sanasini kiriting.')


def lessons_before_the_timetable(group, month):
    """The month's lessons held before the group's timetable was entered on the website. They count in the month's price."""
    first = LessonSession.objects.filter(group=group).aggregate(day=Min('local_date'))['day']
    days = [month + timedelta(days=number) for number in range((first - month).days)] if first else []
    weekdays = list(LessonSchedule.objects.filter(group=group, is_active=True).values_list('weekday', flat=True))
    return sum(weekdays.count(day.weekday()) for day in days)


def share_of_month(price, lessons, earlier):
    return round(price * lessons / (lessons + earlier))


@transaction.atomic
def preview(*, actor, enrollment_id, month):
    _actor(actor)
    enrollment = Enrollment.objects.select_related('group').get(pk=enrollment_id)
    result = calculate(enrollment, month)
    return {**result, 'fingerprint': services.digest(result)}


@transaction.atomic
def issue_invoice(*, actor, enrollment_id, month, fingerprint, key, due_date=None):
    actor = _actor(actor)
    payload = dict(enrollment_id=str(enrollment_id), month=month, fingerprint=fingerprint, due_date=due_date)
    key, result = services.request_result(actor, 'invoice', key, payload, Invoice)
    if result:
        return result
    enrollment = Enrollment.objects.get(pk=enrollment_id)
    Group.objects.select_for_update().get(pk=enrollment.group_id)
    Student.objects.select_for_update().get(pk=enrollment.student_id)
    enrollment = Enrollment.objects.select_for_update().select_related('group').get(pk=enrollment_id)
    # Membership and schedule writers also lock the group before changes.
    check_status(enrollment, month)
    if Invoice.objects.filter(enrollment=enrollment, billing_month=month).exists():
        raise Conflict('Bu oy uchun invoice chiqarilgan. Tuzatish yozuvidan foydalaning.')
    calculation = calculate(enrollment, month)
    if services.digest(calculation) != fingerprint:
        raise Conflict('Hisob asosi o‘zgargan. Oldindan ko‘rishni yangilang va qayta tasdiqlang.')
    invoice = Invoice(enrollment=enrollment, billing_month=month, gross=calculation['gross'],
        discount=calculation['discount'], net=calculation['net'], calculation=calculation, due_date=due_date, actor=actor)
    invoice.full_clean()
    invoice.save()
    return services.finish(actor, 'invoice', key, payload, invoice)


def timezone_month():
    from academics.lessons import tashkent_today
    return tashkent_today().replace(day=1)


@transaction.atomic
def reprice_invoice(*, actor, invoice_id, fingerprint, reason, key):
    from .models import InvoiceAdjustment
    actor = _actor(actor)
    payload = dict(invoice_id=str(invoice_id), fingerprint=fingerprint, reason=reason)
    key, result = services.request_result(actor, 'reprice', key, payload, InvoiceAdjustment)
    if result:
        return result
    invoice = Invoice.objects.select_related('enrollment').get(pk=invoice_id)
    Group.objects.select_for_update().get(pk=invoice.enrollment.group_id)
    Student.objects.select_for_update().get(pk=invoice.enrollment.student_id)
    enrollment = Enrollment.objects.select_for_update().select_related('group').get(pk=invoice.enrollment_id)
    calculation = calculate(enrollment, invoice.billing_month)
    if services.digest(calculation) != fingerprint:
        raise Conflict('Hisob o‘zgargan. Oldindan ko‘rishni yangilang.')
    delta = calculation['net'] - services.invoice_state(invoice)['obligation']
    if delta == 0:
        raise ValidationError('Tuzatish kerak emas: joriy majburiyat hisobga teng.')
    result = services.adjust_invoice(actor=actor, invoice_id=invoice_id, amount=delta, reason=reason, key=key,
        calculation=calculation)
    return services.finish(actor, 'reprice', key, payload, result, reason)
