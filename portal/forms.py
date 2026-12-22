import uuid

from django import forms

from .models import Contest, Question


class SignInForm(forms.Form):
    code = forms.CharField(label='ID raqamingiz', max_length=32, widget=forms.TextInput(attrs={
        'placeholder': 'SLC-00001', 'autocomplete': 'username', 'autocapitalize': 'characters'}))
    password = forms.CharField(label='Parol', max_length=64, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    init_data = forms.CharField(required=False, max_length=4096, widget=forms.HiddenInput(attrs={'data-init-data': ''}))


class FeedbackForm(forms.Form):
    text = forms.CharField(label='Fikringiz', max_length=500, widget=forms.Textarea(attrs={'rows': 5,
        'placeholder': 'Ilovada yoki darsda nimani yaxshilaylik?'}))


class OrderForm(forms.Form):
    key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['course', 'level', 'text', 'option_1', 'option_2', 'option_3', 'option_4', 'answer', 'explanation']
        widgets = {'text': forms.Textarea(attrs={'rows': 3}), 'explanation': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, courses, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = courses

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
