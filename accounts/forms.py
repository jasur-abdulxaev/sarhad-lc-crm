from django import forms
from django.conf import settings
from .models import User


class LoginForm(forms.Form):
    username = forms.CharField(label='Login', max_length=150)
    password = forms.CharField(label='Parol', widget=forms.PasswordInput)
    mfa_code = forms.CharField(label='Superadmin tasdiqlash kodi', max_length=6, required=False,
        widget=forms.PasswordInput(attrs={'inputmode': 'numeric', 'autocomplete': 'one-time-code'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not settings.OWNER_MFA_REQUIRED:
            self.fields.pop('mfa_code')


class StaffForm(forms.Form):
    username = forms.CharField(label='Login', max_length=150)
    first_name = forms.CharField(label='Ism', max_length=150)
    role = forms.ChoiceField(label='Rol')
    password = forms.CharField(label='Vaqtinchalik parol', min_length=8, widget=forms.PasswordInput,
        help_text='Kamida 8 belgi. Juda keng tarqalgan yoki faqat raqamlardan iborat parol tanlamang.')

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [(User.Role.TEACHER, 'O‘qituvchi')]
        if actor.role == User.Role.SUPERADMIN:
            choices.append((User.Role.ADMIN, 'Administrator'))
        self.fields['role'].choices = choices


class StateForm(forms.Form):
    active = forms.TypedChoiceField(
        label='Holat', choices=[('1', 'Faol'), ('0', 'Bloklangan')], coerce=lambda x: x == '1',
    )
    reason = forms.CharField(label='Sabab', max_length=300)


class ResetForm(forms.Form):
    password = forms.CharField(label='Yangi vaqtinchalik parol', min_length=8, widget=forms.PasswordInput,
        help_text='Kamida 8 belgi. Juda keng tarqalgan yoki faqat raqamlardan iborat parol tanlamang.')
