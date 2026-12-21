from django.db import IntegrityError

from .services import Conflict

# Owner 2026-12-21: database constraint names are shown as plain words on the field they concern.
CONSTRAINT_MESSAGES = {
    'unique_group_name': ('name', 'Bu nomdagi guruh allaqachon bor. Nomga farq qo‘shing, masalan raqam yoki vaqt: “2”, “kechki”.'),
    'unique_course_name': ('name', 'Bu nomdagi kurs allaqachon bor. Kurslar ro‘yxatini tekshiring.'),
    'unique_room_name': ('name', 'Bu nomdagi xona allaqachon bor. Boshqa nom bering.'),
}


def _plain(message):
    for constraint, (field, text) in CONSTRAINT_MESSAGES.items():
        if constraint in message:
            return field, text
    return None, message


def add_form_errors(form, error):
    if isinstance(error, Conflict):
        form.add_error(None, str(error))
        return 409
    if isinstance(error, IntegrityError):
        field, text = _plain(str(error))
        if field in form.fields:
            form.add_error(field, text)
            return 400
        form.add_error(None, 'Takroriy yoki ziddiyatli yozuv. Ma’lumotlarni tekshiring.')
        return 400
    for message in error.messages:
        field, text = _plain(message)
        form.add_error(field if field in form.fields else None, text)
    return 400
