import uuid

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import RangeOperators
from django.db import models
from django.db.models import F, Q

from academics.models import Enrollment, Record, Student, date_span


class IdempotencyRecord(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    operation = models.CharField(max_length=32)
    key = models.UUIDField()
    payload_hash = models.CharField(max_length=64)
    result_id = models.UUIDField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['actor', 'operation', 'key'], name='billing_unique_request')]


class Invoice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT)
    billing_month = models.DateField()
    gross = models.PositiveBigIntegerField()
    discount = models.PositiveBigIntegerField()
    net = models.PositiveBigIntegerField()
    due_date = models.DateField(null=True, blank=True)
    calculation = models.JSONField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-billing_month', '-created_at']
        constraints = [
            models.UniqueConstraint(fields=['enrollment', 'billing_month'], name='unique_enrollment_invoice_month'),
            models.CheckConstraint(condition=Q(discount__lte=F('gross')) & Q(net=F('gross') - F('discount')), name='invoice_amounts_match'),
            models.CheckConstraint(condition=Q(billing_month__day=1), name='invoice_month_first'),
        ]

    def __str__(self):
        return f'{self.enrollment.student} · {self.billing_month:%Y-%m}'


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = 'cash', 'Naqd'
        CARD = 'card', 'Karta'
        BANK = 'bank', 'Bank o‘tkazmasi'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    amount = models.PositiveBigIntegerField()
    method = models.CharField(max_length=8, choices=Method.choices)
    received_at = models.DateTimeField()
    reference = models.CharField(max_length=200, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-received_at', '-created_at']
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name='payment_positive'),
            models.CheckConstraint(condition=Q(method__in=['cash', 'card', 'bank']), name='payment_method_valid'),
        ]

    def __str__(self):
        return f'{self.student} · {self.amount} so‘m · {self.received_at:%Y-%m-%d}'


class Allocation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name='allocations')
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='allocations')
    amount = models.PositiveBigIntegerField()
    effective_at = models.DateTimeField(null=True, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name='allocation_positive')]


class Refund(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name='refunds')
    amount = models.PositiveBigIntegerField()
    paid_at = models.DateTimeField()
    reason = models.CharField(max_length=300)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name='refund_positive')]


class AllocationReversal(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    allocation = models.ForeignKey(Allocation, on_delete=models.PROTECT, related_name='reversals')
    refund = models.ForeignKey(Refund, on_delete=models.PROTECT, related_name='reversals', null=True, blank=True)
    adjustment = models.ForeignKey('InvoiceAdjustment', on_delete=models.PROTECT, related_name='reversals', null=True, blank=True)
    amount = models.PositiveBigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(amount__gt=0), name='allocation_reversal_positive'),
            models.CheckConstraint(condition=(Q(refund__isnull=False, adjustment__isnull=True)
                | Q(refund__isnull=True, adjustment__isnull=False)), name='reversal_one_source')]


class InvoiceAdjustment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='adjustments')
    amount = models.BigIntegerField()
    reason = models.CharField(max_length=300)
    calculation = models.JSONField(default=dict, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=~Q(amount=0), name='adjustment_nonzero')]


class BillingTerms(Record):
    is_active = models.BooleanField(default=True)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name='billing_terms')
    start_month = models.DateField()
    end_month = models.DateField()
    monthly_price = models.PositiveBigIntegerField()
    discount_kind = models.CharField(max_length=8, choices=[('none', 'Yo‘q'), ('percent', 'Foiz'), ('fixed', 'Summa')])
    discount_value = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    reason = models.CharField(max_length=300)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            ExclusionConstraint(name='billing_terms_no_overlap', expressions=[
                ('enrollment', RangeOperators.EQUAL), (date_span('start_month', 'end_month'), RangeOperators.OVERLAPS),
            ], condition=Q(is_active=True)),
            models.CheckConstraint(condition=Q(end_month__gte=F('start_month')), name='terms_valid_months'),
            models.CheckConstraint(condition=Q(start_month__day=1, end_month__day=1), name='terms_month_first'),
            models.CheckConstraint(condition=Q(discount_value__gte=0), name='terms_discount_nonnegative'),
            models.CheckConstraint(condition=(Q(discount_kind='none', discount_value=0)
                | Q(discount_kind='percent', discount_value__lte=100)
                | Q(discount_kind='fixed')), name='terms_discount_valid'),
        ]


class EnrollmentFreeze(Record):
    is_active = models.BooleanField(default=True)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT, related_name='freezes')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=300)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F('start_date')), name='freeze_valid_dates'),
            ExclusionConstraint(name='freeze_no_overlap', expressions=[
                ('enrollment', RangeOperators.EQUAL), (date_span('start_date', 'end_date'), RangeOperators.OVERLAPS),
            ], condition=Q(is_active=True)),
        ]
