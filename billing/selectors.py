"""Read-only debt projections shared by the debtors list and the group roster colour marks."""
from django.db.models import F, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce, Greatest
from django.utils import timezone

from .models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment, Payment, Refund


def _sum(qs, field='amount'):
    return Coalesce(Subquery(qs.values(field).annotate(total=Sum('amount')).values('total')[:1]), Value(0))


def invoices_with_debt(invoices=None):
    """Annotate each invoice with `debt`, the same rule as services.invoice_state, in one query."""
    invoices = Invoice.objects.all() if invoices is None else invoices
    return invoices.annotate(
        adjusted=_sum(InvoiceAdjustment.objects.filter(invoice=OuterRef('pk')), 'invoice'),
        allocated=_sum(Allocation.objects.filter(invoice=OuterRef('pk')), 'invoice'),
        reversed_amount=_sum(AllocationReversal.objects.filter(allocation__invoice=OuterRef('pk')), 'allocation__invoice'),
    ).annotate(debt=Greatest(F('net') + F('adjusted') - F('allocated') + F('reversed_amount'), Value(0)))


def _expected():
    """A bill whose first unpaid day has not come yet is not a debt (D68): the pupil paid until that day."""
    return Q(due_date__isnull=True) | Q(due_date__lte=timezone.localdate())


def open_payments(student_ids):
    """{student_id: [(payment_id, left), ...]}, oldest first: money received but not yet put on a bill."""
    rows = Payment.objects.filter(student_id__in=list(student_ids)).annotate(
        left=F('amount') - _sum(Refund.objects.filter(payment=OuterRef('pk')), 'payment')
        - _sum(Allocation.objects.filter(payment=OuterRef('pk')), 'payment')
        + _sum(AllocationReversal.objects.filter(allocation__payment=OuterRef('pk')), 'allocation__payment'),
    ).filter(left__gt=0).order_by('received_at', 'created_at', 'pk')
    found = {}
    for student_id, payment_id, left in rows.values_list('student_id', 'pk', 'left'):
        found.setdefault(student_id, []).append((payment_id, left))
    return found


RANK = {'paid': 0, 'partial': 1, 'debt': 2}


def payment_marks(student_ids):
    """{student_id: 'debt' | 'partial' | 'paid'}; no invoice means no mark. No amounts leave this function.

    An owing invoice with nothing paid is 'debt', one with some money on it is 'partial'.
    A student's mark is their worst invoice, so an untouched old month stays red.
    """
    marks = {}
    rows = invoices_with_debt(Invoice.objects.filter(_expected(), enrollment__student_id__in=list(student_ids))).values_list(
        'enrollment__student_id', 'debt', 'allocated', 'reversed_amount')
    for student_id, debt, allocated, reversed_amount in rows:
        mark = 'paid' if debt <= 0 else 'partial' if allocated - reversed_amount > 0 else 'debt'
        key = str(student_id)
        if RANK[mark] >= RANK.get(marks.get(key), -1):
            marks[key] = mark
    return marks


def debtors():
    """One row per student with unpaid invoices, largest debt first."""
    rows, today = {}, timezone.localdate()
    for invoice in invoices_with_debt().filter(_expected(), debt__gt=0).select_related(
            'enrollment__student', 'enrollment__group').order_by('billing_month'):
        student = invoice.enrollment.student
        row = rows.setdefault(student.pk, {'student': student, 'debt': 0, 'months': [], 'groups': [],
                                           'oldest': invoice.billing_month, 'overdue': False})
        row['debt'] += invoice.debt
        row['months'].append(invoice.billing_month)
        if invoice.enrollment.group.name not in row['groups']:
            row['groups'].append(invoice.enrollment.group.name)
        if invoice.due_date and invoice.due_date < today:
            row['overdue'] = True
    return sorted(rows.values(), key=lambda row: (-row['debt'], row['student'].full_name))
