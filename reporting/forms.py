from django import forms
from django.utils import timezone

from accounts.models import User
from billing.forms import RequestForm
from billing.services import MAX_MONEY


class MonthForm(forms.Form):
    month = forms.DateField(label='Oy (birinchi sana)', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))


class AgreementForm(RequestForm):
    teacher_id = forms.ModelChoiceField(label='Teacher', queryset=User.objects.filter(role='TEACHER'))
    percentage = forms.DecimalField(label='Kelishilgan foiz', min_value=0, max_value=100, decimal_places=2, max_digits=5)
    start_date = forms.DateField(label='Birinchi sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    end_date = forms.DateField(label='Oxirgi sana (ixtiyoriy)', required=False, widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    reason = forms.CharField(label='Kelishuv sababi', max_length=300)


class RateForm(RequestForm):
    percentage = forms.DecimalField(label='O‘qituvchining foizi (%)', min_value=0, max_value=100, decimal_places=2, max_digits=5,
        help_text='O‘quvchi to‘lagan puldan shuncha foizi o‘qituvchiga hisoblanadi.')
    start_date = forms.DateField(label='Qaysi kundan', widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        help_text='Bu kungacha bo‘lgan darslar eski foizda qoladi.')

    def __init__(self, *args, first, **kwargs):
        super().__init__(*args, **kwargs)
        if first:
            del self.fields['start_date']


class CloseAgreementForm(RequestForm):
    expected_version = forms.IntegerField(widget=forms.HiddenInput)
    end_date = forms.DateField(label='Oxirgi faol sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    reason = forms.CharField(label='Sabab', max_length=300)


class CashTimeForm(RequestForm):
    paid_at = forms.DateTimeField(label='Haqiqiy to‘langan vaqt (Toshkent)',
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M:%S', attrs={'type': 'datetime-local', 'step': '1'}))
    paid_at_exact = forms.DateTimeField(widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            now = timezone.localtime()
            self.initial.setdefault('paid_at', now)
            self.initial.setdefault('paid_at_exact', now)

    def clean(self):
        data = super().clean()
        given, exact = data.get('paid_at'), data.pop('paid_at_exact', None)
        if given and exact and given.replace(microsecond=0) == exact.replace(microsecond=0):
            data['paid_at'] = exact
        return data


class CashForm(CashTimeForm):
    kind = forms.ChoiceField(label='Turi', choices=[('expense', 'Xarajat'), ('payout', 'Maosh to‘lovi')])
    teacher_id = forms.ModelChoiceField(label='Teacher (faqat maoshda)', queryset=User.objects.filter(role='TEACHER'), required=False)
    amount = forms.IntegerField(label='Summa (so‘m)', min_value=1, max_value=MAX_MONEY)
    category = forms.CharField(label='Kategoriya', max_length=100)
    reason = forms.CharField(label='Sabab', max_length=300)


class ReverseCashForm(CashTimeForm):
    reason = forms.CharField(label='Sabab', max_length=300)


class PayrollCorrectionForm(RequestForm):
    teacher_id = forms.ModelChoiceField(label='Teacher', queryset=User.objects.filter(role='TEACHER'))
    amount = forms.IntegerField(label='Farq (+ yoki − so‘m)', min_value=-MAX_MONEY, max_value=MAX_MONEY)
    reason = forms.CharField(label='Tuzatish sababi', max_length=300)
