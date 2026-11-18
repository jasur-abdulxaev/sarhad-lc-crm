"""Parent-contact validation without a country restriction."""
import re
from django.core.exceptions import ValidationError


def validate_contact_phone(value):
    if not re.fullmatch(r'\+?[0-9 ()-]+', value) or not 7 <= len(re.findall(r'[0-9]', value)) <= 15:
        raise ValidationError('Telefon raqamini to‘g‘ri kiriting. Masalan: +998 90 123 45 67.', code='invalid_phone')


def validate_contact_name(value):
    if not value.strip():
        raise ValidationError('Kontakt egasining ism-familiyasini kiriting.', code='blank')


def valid_contact_phone(value):
    try:
        validate_contact_phone(value)
    except ValidationError:
        return False
    return True
