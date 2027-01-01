import uuid

from django import forms
from django.utils import timezone

from academics.models import Enrollment, Student
from .models import Invoice, Payment
from .services import MAX_MONEY


class RequestForm(forms.Form):
    key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)


class InvoiceForm(forms.Form):
    enrollment_id = forms.ModelChoiceField(label='Guruhdagi o‘quvchi', queryset=Enrollment.objects.select_related('student', 'group'))
    month = forms.DateField(label='Hisob oyi (birinchi sana)', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    due_date = forms.DateField(label='To‘lov muddati (ixtiyoriy)', required=False, widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['enrollment_id'].label_from_instance = lambda obj: f'{obj.student} · {obj.group.name}'


class PaymentForm(RequestForm):
    student_id = forms.ModelChoiceField(label='O‘quvchi', queryset=Student.objects.all())
    amount = forms.IntegerField(label='Summa (so‘m)', min_value=1, max_value=MAX_MONEY)
    method = forms.ChoiceField(label='To‘lov usuli', choices=Payment.Method.choices)
    received_at = forms.DateTimeField(label='Qabul sanasi va vaqti (Toshkent)',
        initial=lambda: timezone.localtime().replace(second=0, microsecond=0),
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}))
    reference = forms.CharField(label='Izoh/reference', max_length=200, required=False)
    invoice_id = forms.ModelChoiceField(label='Invoice (qolgan pul avans bo‘ladi)', queryset=Invoice.objects.select_related('enrollment__student'), required=False)


class AllocationForm(RequestForm):
    invoice_id = forms.ModelChoiceField(label='Invoice', queryset=Invoice.objects.select_related('enrollment__student'))
    amount = forms.IntegerField(label='Ajratiladigan summa', min_value=1, max_value=MAX_MONEY)


class RefundForm(RequestForm):
    amount = forms.IntegerField(label='Qaytariladigan summa', min_value=1, max_value=MAX_MONEY)
    paid_at = forms.DateTimeField(label='Qaytarish vaqti (Toshkent)',
        initial=lambda: timezone.localtime().replace(microsecond=0),
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M:%S', attrs={'type': 'datetime-local', 'step': '1'}))
    reason = forms.CharField(label='Sabab', max_length=300)


class AdjustmentForm(RequestForm):
    amount = forms.IntegerField(label='Tuzatish (+ qarz qo‘shish, − kamaytirish)', min_value=-MAX_MONEY, max_value=MAX_MONEY)
    reason = forms.CharField(label='Sabab', max_length=300)


class TermsForm(RequestForm):
    start_month = forms.DateField(label='Boshlanish oyi (birinchi sana)', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    end_month = forms.DateField(label='Oxirgi oy (birinchi sana)', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    monthly_price = forms.IntegerField(label='Oylik tarif (so‘m)', min_value=0, max_value=MAX_MONEY)
    discount_kind = forms.ChoiceField(label='Chegirma turi', choices=[('none', 'Yo‘q'), ('percent', 'Foiz'), ('fixed', 'Summa')])
    discount_value = forms.DecimalField(label='Chegirma qiymati', min_value=0, max_digits=16, decimal_places=2, initial=0)
    reason = forms.CharField(label='Sabab', max_length=300)
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)


class FreezeForm(RequestForm):
    start_date = forms.DateField(label='Birinchi bepul sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    end_date = forms.DateField(label='Oxirgi bepul sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    reason = forms.CharField(label='Muzlatish sababi', max_length=300)


class CancelFreezeForm(RequestForm):
    expected_version = forms.IntegerField(widget=forms.HiddenInput)
    reason = forms.CharField(label='Bekor qilish sababi', max_length=300)
