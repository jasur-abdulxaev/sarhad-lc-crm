import uuid
from datetime import date, datetime, timedelta

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from accounts.models import User
from accounts.policies import management_required
from academics.lessons import tashkent_today
from academics.services import Conflict
from academics.form_errors import add_form_errors
from . import forms, payroll, reports
from .models import CashEntry, PayrollLine, ReportSnapshot, SalaryAgreement

LABELS = [('gross', 'Hisoblangan asosiy summa'), ('discount', 'Asl chegirmalar'), ('billed_net', 'Davr uchun sof hisob'),
    ('collected', 'Tushgan to‘lov'), ('refunds', 'Qaytarilgan pul'), ('net_receipts', 'Sof tushum'),
    ('expenses', 'Haqiqiy xarajat'), ('payouts', 'Haqiqiy maosh to‘lovi'), ('net_cash_movement', 'Sof pul harakati'),
    ('debt', 'Davr oxiridagi qarz'), ('credit', 'Ajratilmagan avans')]


def _error(request, error):
    message = 'Ziddiyatli yozuv. Sahifani yangilang va qayta urinib ko‘ring.' if isinstance(error, IntegrityError) else (
        ' '.join(error.messages) if isinstance(error, ValidationError) else str(error))
    return render(request, 'reporting/error.html', {'error': message}, status=409 if isinstance(error, Conflict) else 400)


def get_body(request):
    if request.GET.get('snapshot'):
        return get_object_or_404(ReportSnapshot, pk=request.GET['snapshot']).body
    form = forms.MonthForm(request.GET if 'month' in request.GET else {'month': tashkent_today().replace(day=1)})
    if not form.is_valid():
        raise ValidationError('Oy noto‘g‘ri.')
    return reports.month_report(actor=request.user, month=form.cleaned_data['month'])


@management_required
@require_GET
def index(request):
    try:
        body = get_body(request)
    except ValidationError as exc:
        return _error(request, exc)
    return render(request, 'reporting/report.html', {'body': body,
        'attendance_buckets': reports.attendance_buckets(body['attendance']),
        'student_page': Paginator(body['students'], 50).get_page(request.GET.get('student_page')),
        'group_page': Paginator(body['groups'], 25).get_page(request.GET.get('group_page')),
        'metrics': [(label, body['summary'][key]) for key, label in LABELS],
        'form': forms.MonthForm(initial={'month': body['month']}), 'key': uuid.uuid4(),
        'generated_at': datetime.fromisoformat(body['generated_at']), 'as_of': datetime.fromisoformat(body['as_of']),
        'snapshot': request.GET.get('snapshot'), 'snapshots': ReportSnapshot.objects.filter(month=body['month'])[:20]})


@management_required
@require_GET
def export(request):
    try:
        body = get_body(request)
    except ValidationError as exc:
        return HttpResponse(str(exc), status=400)
    response = HttpResponse(reports.export_csv(body), content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="sarhad-{body["month"]}.csv"'
    return response


@management_required
@require_POST
def save_snapshot(request):
    try:
        obj = reports.snapshot(actor=request.user, month=date.fromisoformat(request.POST.get('month', '')),
            fingerprint=request.POST.get('fingerprint'), reason=request.POST.get('reason', ''), key=request.POST.get('key'))
    except (ValueError, ValidationError, IntegrityError, Conflict) as exc:
        return _error(request, exc)
    return redirect(reverse('reports:index') + '?snapshot=' + str(obj.pk))


@management_required
@require_POST
def sync(request):
    try:
        payroll.sync_payroll(actor=request.user)
    except (ValidationError, IntegrityError) as exc:
        return _error(request, exc)
    return redirect('reports:index')


@management_required
@require_GET
def agreements(request):
    return render(request, 'reporting/agreements.html', {'rows': SalaryAgreement.objects.select_related('teacher').order_by('-start_date')})


def _form(request, form, title, status=200, hint=''):
    return render(request, 'academics/form.html', {'form': form, 'title': title, 'hint': hint,
        'back': reverse('reports:index')}, status=status)


def _owner(request):
    if request.user.role != User.Role.SUPERADMIN:
        raise PermissionDenied


@management_required
@require_http_methods(['GET', 'POST'])
def rate(request, pk):
    """The administrator enters a teacher's percentage once; only the owner changes it (D63)."""
    teacher = get_object_or_404(User, pk=pk, role=User.Role.TEACHER)
    name = teacher.get_full_name() or teacher.username
    last = SalaryAgreement.objects.filter(teacher=teacher).order_by('-start_date').first()
    initial, hint = {}, 'Foiz bir marta kiritiladi. Keyin uni faqat egasi o‘zgartira oladi.'
    if last:
        _owner(request)
        percent = f'{last.percentage.normalize():f}'
        initial = {'percentage': percent, 'start_date': max(tashkent_today(), last.start_date) + timedelta(days=1)}
        hint = f'Hozirgi foiz: {percent}%, {last.start_date:%d.%m.%Y} dan.'
    form = forms.RateForm(request.POST or None, first=last is None, initial=initial)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            payroll.set_rate(actor=request.user, teacher_id=teacher.pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            messages.success(request, f'{name}: foiz saqlandi.')
            return redirect('academics:teachers')
    elif request.method == 'POST':
        status = 400
    return render(request, 'academics/form.html', {'form': form, 'title': f'{name}: foizi', 'hint': hint,
        'back': reverse('academics:teachers')}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def agreement_create(request):
    _owner(request)
    form = forms.AgreementForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['teacher_id'] = data['teacher_id'].pk
        try:
            payroll.create_agreement(actor=request.user, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('reports:agreements')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Teacher foiz kelishuvi', status, 'Foiz dars sanasiga qarab olinadi. Ustma-ust kelishuv mumkin emas.')


@management_required
@require_http_methods(['GET', 'POST'])
def agreement_close(request, pk):
    _owner(request)
    obj = get_object_or_404(SalaryAgreement, pk=pk)
    form = forms.CloseAgreementForm(request.POST if request.method == 'POST' else None, initial={'expected_version': obj.version})
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            payroll.close_agreement(actor=request.user, agreement_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('reports:agreements')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Foiz davrini yakunlash', status, 'Oxirgi sana ham eski foizga kiradi. Keyingi kelishuv ertasi kuni boshlanadi.')


@management_required
@require_GET
def cash_history(request):
    rows = CashEntry.objects.select_related('teacher').all()
    return render(request, 'reporting/cash.html', {'page': Paginator(rows, 25).get_page(request.GET.get('page'))})


@management_required
@require_http_methods(['GET', 'POST'])
def cash_create(request):
    form = forms.CashForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['teacher_id'] = data['teacher_id'].pk if data['teacher_id'] else None
        try:
            payroll.record_cash(actor=request.user, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('reports:cash')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Haqiqiy xarajat yoki maosh to‘lovi', status, 'Hisoblangan ulush o‘zi cash xarajat emas. Maosh to‘lovi berilmagan ulushdan oshmaydi.')


@management_required
@require_http_methods(['GET', 'POST'])
def cash_reverse(request, pk):
    get_object_or_404(CashEntry, pk=pk)
    form = forms.ReverseCashForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            payroll.reverse_cash(actor=request.user, entry_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('reports:cash')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Chiqimni sabab bilan qaytarish', status)


@management_required
@require_http_methods(['GET', 'POST'])
def payroll_correct(request):
    form = forms.PayrollCorrectionForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['teacher_id'] = data['teacher_id'].pk
        try:
            payroll.manual_correction(actor=request.user, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('reports:index')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Maosh ulushini sabab bilan tuzatish', status, 'Farq joriy oyga yangi satr bilan yoziladi. Oldingi hisob o‘zgarmaydi.')


@management_required
@require_GET
def payroll_history(request):
    rows = PayrollLine.objects.select_related('teacher', 'source', 'allocation').order_by('-source__effective_at', '-pk')
    return render(request, 'reporting/payroll.html', {'page': Paginator(rows, 25).get_page(request.GET.get('page'))})
