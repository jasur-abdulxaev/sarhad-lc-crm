"""Read-only debt projections shared by the debtors list and the group roster colour marks."""
from django.db.models import F, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce, Greatest
from django.utils import timezone

from .models import Allocation, AllocationReversal, Invoice, InvoiceAdjustment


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


def payment_marks(student_ids):
    """{student_id: 'debt' | 'paid'}; students without any invoice get no mark. No amounts leave this function."""
    marks = {}
    for student_id, debt in invoices_with_debt(Invoice.objects.filter(
            enrollment__student_id__in=list(student_ids))).values_list('enrollment__student_id', 'debt'):
        if debt > 0:
            marks[str(student_id)] = 'debt'
        else:
            marks.setdefault(str(student_id), 'paid')
    return marks


def debtors():
    """One row per student with unpaid invoices, largest debt first."""
    rows, today = {}, timezone.localdate()
    for invoice in invoices_with_debt().filter(debt__gt=0).select_related(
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
