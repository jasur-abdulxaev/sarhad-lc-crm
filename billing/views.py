import uuid

from django.core import signing
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from accounts.policies import management_required
from academics.models import Enrollment
from academics.services import Conflict
from academics.form_errors import add_form_errors
from . import forms, invoicing, services
from .models import BillingTerms, EnrollmentFreeze, Invoice, Payment


@management_required
@require_GET
def index(request):
    query = request.GET.get('q', '').strip()[:100]
    enrollments = Enrollment.objects.select_related('student', 'group').order_by('student__full_name', 'id')
    if query:
        enrollments = enrollments.filter(Q(student__full_name__icontains=query) | Q(student__internal_code__icontains=query))
    invoices = Invoice.objects.select_related('enrollment__student', 'enrollment__group')
    payments = Payment.objects.select_related('student')
    if query:
        invoices = invoices.filter(enrollment__in=enrollments)
        payments = payments.filter(Q(student__full_name__icontains=query) | Q(student__internal_code__icontains=query))
    tab = request.GET.get('tab') if request.GET.get('tab') in ('invoices', 'enrollments') else 'payments'
    return render(request, 'billing/index.html', {'query': query, 'tab': tab,
        'enrollments': Paginator(enrollments, 25).get_page(request.GET.get('page')),
        'invoices': Paginator(invoices, 25).get_page(request.GET.get('invoices')),
        'payments': Paginator(payments, 25).get_page(request.GET.get('payments'))})


@management_required
@require_GET
def debtors(request):
    from .selectors import debtors as debtor_rows
    rows = debtor_rows()
    return render(request, 'billing/debtors.html', {'page': Paginator(rows, 50).get_page(request.GET.get('page')),
        'total_debt': sum(row['debt'] for row in rows), 'count': len(rows)})


@management_required
@require_GET
def enrollment_detail(request, pk):
    obj = get_object_or_404(Enrollment.objects.select_related('student', 'group'), pk=pk)
    return render(request, 'billing/enrollment.html', {'obj': obj, 'terms': obj.billing_terms.order_by('-created_at'),
        'freezes': obj.freezes.order_by('-created_at'), 'invoices': Invoice.objects.filter(enrollment=obj)})


@management_required
@require_http_methods(['GET', 'POST'])
def issue(request):
    if request.method == 'POST' and 'preview_token' in request.POST:
        try:
            data = signing.loads(request.POST['preview_token'], salt='invoice-preview', max_age=1800)
            if data['actor'] != str(request.user.pk):
                raise signing.BadSignature
            from datetime import date
            obj = invoicing.issue_invoice(actor=request.user, enrollment_id=data['enrollment'],
                month=date.fromisoformat(data['month']), due_date=date.fromisoformat(data['due']) if data['due'] else None,
                fingerprint=data['fingerprint'], key=data['key'])
        except signing.BadSignature:
            return render(request, 'billing/error.html', {'error': 'Tasdiqlash muddati o‘tgan. Hisobni qayta ko‘ring.'}, status=400)
        except (ValidationError, IntegrityError, Conflict) as exc:
            return render(request, 'billing/error.html', {'error': str(exc)}, status=409 if isinstance(exc, Conflict) else 400)
        return redirect('billing:invoice', pk=obj.pk)
    form = forms.InvoiceForm(request.POST if request.method == 'POST' else None,
        initial={'enrollment_id': request.GET.get('enrollment')})
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            calculation = invoicing.preview(actor=request.user, enrollment_id=data['enrollment_id'].pk, month=data['month'])
        except ValidationError as exc:
            add_form_errors(form, exc)
        else:
            token = signing.dumps({'actor': str(request.user.pk), 'enrollment': str(data['enrollment_id'].pk),
                'month': str(data['month']), 'due': str(data['due_date']) if data['due_date'] else None,
                'fingerprint': calculation['fingerprint'], 'key': str(uuid.uuid4())}, salt='invoice-preview')
            return render(request, 'billing/preview.html', {'calculation': calculation, 'token': token,
                'enrollment': data['enrollment_id'], 'month': data['month']})
    return _form(request, form, 'Oylik hisob yaratish', 400 if request.method == 'POST' else 200)


@management_required
@require_GET
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related('enrollment__student', 'enrollment__group'), pk=pk)
    state = services.invoice_state(invoice)
    state['label'] = {'paid': 'To‘langan', 'partial': 'Qisman to‘langan', 'unpaid': 'To‘lanmagan', 'overdue': 'Muddati o‘tgan'}[state['status']]
    return render(request, 'billing/invoice.html', {'obj': invoice, 'state': state,
        'adjustments': invoice.adjustments.order_by('created_at'),
        'allocations': invoice.allocations.select_related('payment').order_by('created_at')})


@management_required
@require_GET
def payment_detail(request, pk):
    payment = get_object_or_404(Payment.objects.select_related('student'), pk=pk)
    return render(request, 'billing/payment.html', {'obj': payment, 'available': services.available(payment),
        'refunded': services.total(payment.refunds.all()), 'refunds': payment.refunds.order_by('created_at'),
        'allocations': payment.allocations.select_related('invoice').order_by('created_at')})


def _form(request, form, title, status=200, hint=''):
    return render(request, 'academics/form.html', {'form': form, 'title': title, 'hint': hint,
        'back': reverse('billing:index')}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def payment_create(request):
    form = forms.PaymentForm(request.POST if request.method == 'POST' else None,
        initial={'student_id': request.GET.get('student'), 'invoice_id': request.GET.get('invoice')})
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['student_id'] = data['student_id'].pk
        data['invoice_id'] = data['invoice_id'].pk if data['invoice_id'] else None
        try:
            payment = services.receive_payment(actor=request.user, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:payment', pk=payment.pk)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'To‘lov qabul qilish', status, 'Ichki receipt; davlat fiskal cheki emas.')


@management_required
@require_http_methods(['GET', 'POST'])
def payment_action(request, pk, action):
    payment = get_object_or_404(Payment, pk=pk)
    form = (forms.AllocationForm if action == 'allocate' else forms.RefundForm)(request.POST if request.method == 'POST' else None)
    if action == 'allocate':
        form.fields['invoice_id'].queryset = Invoice.objects.filter(enrollment__student_id=payment.student_id).select_related('enrollment__student')
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        if action == 'allocate':
            data['invoice_id'] = data['invoice_id'].pk
        try:
            (services.allocate_credit if action == 'allocate' else services.refund_payment)(actor=request.user, payment_id=pk, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:payment', pk=pk)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Avansni ajratish' if action == 'allocate' else 'Pul qaytarish', status,
        '' if action == 'allocate' else 'Refund avval ajratilmagan avansdan olinadi; yetmasa oxirgi ajratmalardan qaytarilib, tegishli invoice qarzi ochiladi.')


@management_required
@require_http_methods(['GET', 'POST'])
def adjustment(request, pk):
    get_object_or_404(Invoice, pk=pk)
    form = forms.AdjustmentForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            services.adjust_invoice(actor=request.user, invoice_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:invoice', pk=pk)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Invoice tuzatishi', status,
        'Asl invoice saqlanadi. Ortiqcha ajratilgan to‘lov avansga qaytadi; pulni real qaytarish alohida amal.')


@management_required
@require_http_methods(['GET', 'POST'])
def terms_edit(request, enrollment_id, pk=None):
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id)
    old = get_object_or_404(BillingTerms, pk=pk, enrollment=enrollment, is_active=True) if pk else None
    initial = {key: getattr(old, key) for key in forms.TermsForm.base_fields if hasattr(old, key)} if old else {}
    if old:
        initial['expected_version'] = old.version
    form = forms.TermsForm(request.POST if request.method == 'POST' else None, initial=initial)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            services.create_terms(actor=request.user, enrollment_id=enrollment_id, replace_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:enrollment', pk=enrollment_id)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Tarif va chegirma', status, 'Chiqarilgan invoicelar o‘zgarmaydi; kerak bo‘lsa hisobni qayta ko‘rib, tuzatishni tasdiqlang.')


@management_required
@require_http_methods(['GET', 'POST'])
def freeze(request, enrollment_id):
    get_object_or_404(Enrollment, pk=enrollment_id)
    form = forms.FreezeForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            services.freeze_enrollment(actor=request.user, enrollment_id=enrollment_id, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:enrollment', pk=enrollment_id)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'O‘qishni muzlatish', status, 'Ikkala chegara sanasi ham bepul. Mavjud invoice uchun qayta hisobni ko‘rib, tuzatishni tasdiqlang.')


@management_required
@require_http_methods(['GET', 'POST'])
def unfreeze(request, pk):
    obj = get_object_or_404(EnrollmentFreeze, pk=pk)
    form = forms.CancelFreezeForm(request.POST if request.method == 'POST' else None, initial={'expected_version': obj.version})
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            services.cancel_freeze(actor=request.user, freeze_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('billing:enrollment', pk=obj.enrollment_id)
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Muzlatishni bekor qilish', status)


@management_required
@require_http_methods(['GET', 'POST'])
def reprice(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    error = None
    status = 200
    if request.method == 'POST':
        try:
            invoicing.reprice_invoice(actor=request.user, invoice_id=pk, fingerprint=request.POST.get('fingerprint'),
                reason=request.POST.get('reason', ''), key=request.POST.get('key'))
        except (ValidationError, IntegrityError, Conflict) as exc:
            status, error = (409 if isinstance(exc, Conflict) else 400), str(exc)
        else:
            return redirect('billing:invoice', pk=pk)
    try:
        calculation = invoicing.preview(actor=request.user, enrollment_id=invoice.enrollment_id, month=invoice.billing_month)
    except ValidationError as exc:
        return render(request, 'billing/error.html', {'error': str(exc)}, status=400)
    return render(request, 'billing/reprice.html', {'obj': invoice, 'calculation': calculation,
        'state': services.invoice_state(invoice), 'key': request.POST.get('key') or uuid.uuid4(), 'error': error}, status=status)
