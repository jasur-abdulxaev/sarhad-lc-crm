import uuid

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import RangeOperators
from django.db import models
from django.db.models import F, Q

from academics.models import Record, date_span
from billing.models import Allocation


class SalaryAgreement(Record):
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    reason = models.CharField(max_length=300)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(percentage__gte=0, percentage__lte=100), name='salary_percentage_valid'),
            models.CheckConstraint(condition=Q(end_date__isnull=True) | Q(end_date__gte=F('start_date')), name='salary_dates_valid'),
            ExclusionConstraint(name='salary_no_overlap', expressions=[('teacher', RangeOperators.EQUAL),
                (date_span('start_date', 'end_date'), RangeOperators.OVERLAPS)]),
        ]


class PayrollSource(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=16)
    source_id = models.UUIDField()
    effective_at = models.DateTimeField()
    details = models.JSONField(default=dict)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    reason = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['kind', 'source_id'], name='payroll_unique_source')]


class PayrollLine(models.Model):
    source = models.ForeignKey(PayrollSource, on_delete=models.PROTECT)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    allocation = models.ForeignKey(Allocation, on_delete=models.PROTECT, null=True, blank=True)
    amount = models.BigIntegerField()

    class Meta:
        constraints = [models.CheckConstraint(condition=~Q(amount=0), name='payroll_line_nonzero'),
            models.UniqueConstraint(fields=['source', 'teacher', 'allocation'], nulls_distinct=False, name='payroll_unique_line')]


class PayrollPosition(models.Model):
    allocation = models.OneToOneField(Allocation, primary_key=True, on_delete=models.PROTECT)
    remaining = models.PositiveBigIntegerField()
    weights = models.JSONField()
    shares = models.JSONField()


class CashEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=8, choices=[('expense', 'Xarajat'), ('payout', 'Maosh to‘lovi')])
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    amount = models.BigIntegerField()
    category = models.CharField(max_length=100)
    paid_at = models.DateTimeField()
    reason = models.CharField(max_length=300)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    reversal_of = models.OneToOneField('self', on_delete=models.PROTECT, null=True, blank=True, related_name='reversal')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-paid_at', '-created_at']
        constraints = [models.CheckConstraint(condition=(Q(kind='expense', teacher__isnull=True)
            | Q(kind='payout', teacher__isnull=False)), name='cash_kind_valid'),
            models.CheckConstraint(condition=Q(amount__gt=0, reversal_of__isnull=True)
                | Q(amount__lt=0, reversal_of__isnull=False), name='cash_amount_valid')]


class ReportSnapshot(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    month = models.DateField()
    version = models.PositiveIntegerField()
    body = models.JSONField()
    fingerprint = models.CharField(max_length=64)
    reason = models.CharField(max_length=300)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['month', 'version'], name='report_unique_version')]
