from django.db import IntegrityError

from .services import Conflict


def add_form_errors(form, error):
    if isinstance(error, Conflict):
        form.add_error(None, str(error))
        return 409
    if isinstance(error, IntegrityError):
        form.add_error(None, 'Takroriy yoki ziddiyatli yozuv. Ma’lumotlarni tekshiring.')
        return 400
    for message in error.messages:
        form.add_error(None, message)
    return 400
