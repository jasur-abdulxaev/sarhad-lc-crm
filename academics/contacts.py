"""Parent-contact validation without a country restriction."""
import re
from django.core.exceptions import ValidationError


def validate_contact_phone(value):
    if not re.fullmatch(r'\+?[0-9 ()-]+', value) or not 7 <= len(re.findall(r'[0-9]', value)) <= 15:
        raise ValidationError('Telefon raqamini to‘g‘ri kiriting. Masalan: +998 90 123 45 67.', code='invalid_phone')


def validate_contact_name(value):
    if not value.strip():
        raise ValidationError('Kontakt egasining ism-familiyasini kiriting.', code='blank')


def uzbek_phone(phone):
    """(shown, dialled): 901234567, 998901234567 and +998 (90) 123-45-67 are one Uzbek number. A foreign one stays as written."""
    digits = re.sub(r'\D', '', phone)
    digits = '998' + digits if len(digits) == 9 else digits
    if re.fullmatch(r'998\d{9}', digits):
        return f'+998 {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:]}', f'+{digits}'
    return phone, re.sub(r'[^0-9+]', '', phone)


def valid_contact_phone(value):
    try:
        validate_contact_phone(value)
    except ValidationError:
        return False
    return True
