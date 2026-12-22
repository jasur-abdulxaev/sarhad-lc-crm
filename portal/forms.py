import uuid

from django import forms


class SignInForm(forms.Form):
    code = forms.CharField(label='ID raqamingiz', max_length=32, widget=forms.TextInput(attrs={
        'placeholder': 'SLC-00001', 'autocomplete': 'username', 'autocapitalize': 'characters'}))
    password = forms.CharField(label='Parol', max_length=64, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}))
    init_data = forms.CharField(required=False, max_length=4096, widget=forms.HiddenInput(attrs={'data-init-data': ''}))


class OrderForm(forms.Form):
    key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)
