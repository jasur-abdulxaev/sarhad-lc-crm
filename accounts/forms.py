import re

from django import forms
from django.conf import settings
from django.contrib.auth.forms import PasswordChangeForm
from .models import User
from .photo_field import PhotoField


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

    percentage = forms.DecimalField(label='O‘qituvchining foizi (%)', min_value=0, max_value=100, decimal_places=2, max_digits=5, required=False,
        help_text='O‘quvchi to‘lagan puldan shuncha foizi o‘qituvchiga hisoblanadi. Bir marta kiritiladi, keyin faqat egasi o‘zgartiradi.')
    field_order = ['username', 'first_name', 'role', 'percentage', 'password']

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [(User.Role.TEACHER, 'O‘qituvchi')]
        if actor.role == User.Role.SUPERADMIN:
            choices.append((User.Role.ADMIN, 'Administrator'))
        self.fields['role'].choices = choices
        # The owner may also open an administrator, who has no percentage.
        self.fields['percentage'].required = len(choices) == 1
        if len(choices) > 1:
            self.fields['percentage'].label = 'Foizi (%), faqat o‘qituvchi uchun'

    def clean(self):
        data = super().clean()
        if data.get('role') != User.Role.TEACHER:
            data['percentage'] = None
        elif data.get('percentage') is None and 'percentage' not in self.errors:
            self.add_error('percentage', 'O‘qituvchining foizini kiriting.')
        return data


class StateForm(forms.Form):
    active = forms.TypedChoiceField(
        label='Holat', choices=[('1', 'Faol'), ('0', 'Bloklangan')], coerce=lambda x: x == '1',
    )
    reason = forms.CharField(label='Sabab', max_length=300)


class ResetForm(forms.Form):
    password = forms.CharField(label='Yangi vaqtinchalik parol', min_length=8, widget=forms.PasswordInput,
        help_text='Kamida 8 belgi. Juda keng tarqalgan yoki faqat raqamlardan iborat parol tanlamang.')


PHOTO_MAX_BYTES = 5 * 1024 * 1024


class ProfileForm(forms.Form):
    first_name = forms.CharField(label='Ism', max_length=150)
    last_name = forms.CharField(label='Familiya', max_length=150, required=False)
    phone = forms.CharField(label='Telefon raqami', max_length=20, required=False,
        widget=forms.TextInput(attrs={'inputmode': 'tel', 'autocomplete': 'tel', 'placeholder': '+998 90 123 45 67'}))
    photo = PhotoField(label='Profil rasmi', required=False,
        widget=forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp', 'data-avatar-input': ''}),
        help_text='JPG, PNG yoki WEBP, 5 MB gacha. Rasm kvadrat qilib kesiladi.')
    remove_photo = forms.BooleanField(label='Rasmni olib tashlash', required=False)

    def clean_phone(self):
        raw = self.cleaned_data['phone'].strip()
        if not raw:
            return ''
        digits = re.sub(r'\D', '', raw)
        if len(digits) == 9:
            digits = '998' + digits
        if len(digits) != 12 or not digits.startswith('998'):
            raise forms.ValidationError('Raqamni +998 90 123 45 67 ko‘rinishida kiriting.')
        return f'+{digits[:3]} {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:]}'

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo and photo.size > PHOTO_MAX_BYTES:
            raise forms.ValidationError('Rasm 5 MB dan katta bo‘lmasin.')
        return photo


class UzPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].label = 'Hozirgi parol'
        self.fields['new_password1'].label = 'Yangi parol'
        self.fields['new_password1'].help_text = (
            'Kamida 8 belgi. Ismingizga o‘xshash, juda keng tarqalgan yoki faqat raqamlardan iborat parol tanlamang.')
        self.fields['new_password2'].label = 'Yangi parolni tasdiqlash'
        self.fields['new_password2'].help_text = ''
        self.error_messages = {**self.error_messages,
            'password_incorrect': 'Hozirgi parol noto‘g‘ri kiritildi.',
            'password_mismatch': 'Ikki yangi parol bir xil emas.'}
