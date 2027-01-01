"""A date box of the browser understands only 2027-01-15; any other text in it shows up as an empty box."""
from datetime import date
from importlib import import_module

from django import forms
from django.test import SimpleTestCase


class DateBoxTests(SimpleTestCase):
    def test_a_saved_date_is_shown_when_a_record_is_edited(self):
        seen = 0
        for name in ('academics.forms', 'academics.lesson_views', 'billing.forms', 'portal.forms', 'reporting.forms'):
            for form in vars(import_module(name)).values():
                if not (isinstance(form, type) and issubclass(form, forms.BaseForm)):
                    continue
                for field_name, field in form.base_fields.items():
                    if getattr(field.widget, 'input_type', '') == 'date':
                        seen += 1
                        with self.subTest(form=form.__name__, field=field_name):
                            self.assertIn('value="2027-01-15"', field.widget.render('day', date(2027, 1, 15)))
        self.assertGreater(seen, 10)
