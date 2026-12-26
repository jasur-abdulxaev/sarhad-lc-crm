import re
import uuid

from django import forms

from .models import Contest, GroupGuide, Player, Question


class SignInForm(forms.Form):
    code = forms.CharField(label='Login', max_length=150, widget=forms.TextInput(attrs={
        'placeholder': 'student0001', 'autocomplete': 'username', 'autocapitalize': 'none', 'spellcheck': 'false'}))
    password = forms.CharField(label='Parol', max_length=128, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    init_data = forms.CharField(required=False, max_length=4096, widget=forms.HiddenInput(attrs={'data-init-data': ''}))


class TeacherSignInForm(SignInForm):
    code = forms.CharField(label='Login', max_length=150, widget=forms.TextInput(attrs={
        'autocomplete': 'username', 'autocapitalize': 'none', 'spellcheck': 'false'}))


class PasswordForm(forms.Form):
    old = forms.CharField(label='Hozirgi parol', max_length=128, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    # Shown while typing: children mistype hidden passwords and then cannot come back.
    new = forms.CharField(label='Yangi parol', max_length=128, widget=forms.TextInput(attrs={
        'autocomplete': 'new-password', 'autocapitalize': 'none', 'spellcheck': 'false'}))


class JoinForm(forms.Form):
    """Asked once, on the first launch."""
    name = forms.CharField(label='Ismingiz nima?', max_length=60, widget=forms.TextInput(attrs={
        'placeholder': 'Masalan: Imrona', 'autocomplete': 'given-name', 'data-tg-name': ''}))
    age = forms.TypedChoiceField(label='Yoshingiz nechada?', choices=Player.AGES, coerce=int, widget=forms.RadioSelect)
    gender = forms.ChoiceField(label='Siz kimsiz?', choices=Player.GENDERS, widget=forms.RadioSelect)
    phone = forms.CharField(label='Telefon raqamingiz', max_length=20, widget=forms.TextInput(attrs={
        'type': 'tel', 'inputmode': 'tel', 'autocomplete': 'tel', 'placeholder': '+998 90 123 45 67'}))
    agree = forms.BooleanField(error_messages={'required': 'Davom etish uchun rozilikni belgilang.'})
    init_data = forms.CharField(required=False, max_length=4096, widget=forms.HiddenInput(attrs={'data-init-data': ''}))

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())
        # The name is shown in the open rating: letters only, no links or numbers.
        if not re.fullmatch(r"[^\W\d_]+(?:[ '‘’ʻʼ`-]+[^\W\d_]+)*[‘’ʻʼ']?", name) or len(name) < 2:
            raise forms.ValidationError('Ismingizni harflar bilan yozing.')
        return name

    def clean_phone(self):
        digits = re.sub(r'\D', '', self.cleaned_data['phone'])
        digits = '998' + digits if len(digits) == 9 else digits
        if not re.fullmatch(r'998\d{9}', digits):
            raise forms.ValidationError('Raqamni to‘liq yozing. Masalan: +998 90 123 45 67.')
        return f'+998 {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:]}'


class GuideForm(forms.ModelForm):
    class Meta:
        model = GroupGuide
        fields = ['grade_from', 'grade_to', 'topic']

    def clean(self):
        data = super().clean()
        if data.get('grade_from') and data.get('grade_to') and data['grade_from'] > data['grade_to']:
            self.add_error('grade_to', 'Eng yuqori daraja eng pastidan kichik bo‘lmasin.')
        return data


class FeedbackForm(forms.Form):
    text = forms.CharField(label='Fikringiz', max_length=500, widget=forms.Textarea(attrs={'rows': 5,
        'placeholder': 'Ilovada yoki darsda nimani yaxshilaylik?'}))


class OrderForm(forms.Form):
    key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['course', 'grade', 'text', 'option_1', 'option_2', 'option_3', 'option_4', 'answer', 'explanation']
        widgets = {'text': forms.Textarea(attrs={'rows': 3}), 'explanation': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, courses, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = courses
        self.fields['grade'].required = True
        if self.instance.pk:
            self.initial['grade'] = self.instance.step

    def clean(self):
        data = super().clean()
        options = [(data.get(f'option_{number}') or '').strip() for number in range(1, 5)]
        # Compared exactly: "Toshkent / toshkent" is a real spelling question.
        if all(options) and len(set(options)) != 4:
            self.add_error(None, 'To‘rtta javob bir-biridan farq qilsin.')
        return data


class ContestForm(forms.ModelForm):
    class Meta:
        model = Contest
        fields = ['course', 'level', 'starts_on', 'ends_on', 'prize_1', 'prize_2', 'prize_3']
        widgets = {name: forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d') for name in ('starts_on', 'ends_on')}
