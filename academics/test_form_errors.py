from django import forms
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import SimpleTestCase

from .form_errors import add_form_errors
from .services import Conflict


class FormErrorTests(SimpleTestCase):
    def test_error_messages_and_http_status_are_preserved(self):
        cases = [
            (Conflict('Eskirgan versiya'), 409, 'Eskirgan versiya'),
            (IntegrityError('Internal database trace'), 400, 'Takroriy yoki ziddiyatli yozuv. Ma’lumotlarni tekshiring.'),
            (ValidationError(['Noto‘g‘ri qiymat']), 400, 'Noto‘g‘ri qiymat'),
        ]
        for error, status, message in cases:
            with self.subTest(error=type(error).__name__):
                form = forms.Form({})
                self.assertEqual(add_form_errors(form, error), status)
                self.assertEqual(list(form.non_field_errors()), [message])
