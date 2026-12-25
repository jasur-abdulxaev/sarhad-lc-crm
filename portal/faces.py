"""The profile photo comes from Telegram by itself (D67).

The Mini App sends the data signed by Telegram, the bot asks for that person's photo, and a small copy stays in our
database. Someone who hides the photo in Telegram's privacy settings keeps the letter.
"""
from io import BytesIO

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404, HttpResponse, JsonResponse
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from accounts.models import ProfilePhoto, SecurityEvent, User
from accounts.services import square_photo

from . import teach, telegram
from .models import PupilPhoto
from .views import current_student


def pupil_url(student):
    source = PupilPhoto.objects.filter(pk=student.pk).values_list('source', flat=True).first()
    return f"{reverse('portal:face')}?v={source}" if source else ''


def _new_photo(telegram_id, known):
    """(mark, JPEG) or None. The photo is drawn again by us, so nothing but a picture is ever stored."""
    found = telegram.profile_photo(telegram_id, known)
    try:
        return (found[0], square_photo(BytesIO(found[1]))) if found else None
    except ValidationError:
        return None


def _by_hand(user):
    return bool(user.photo_version) and not user.telegram_photo


def _keep_teacher(user, telegram_id):
    found = None if _by_hand(user) else _new_photo(telegram_id, user.telegram_photo)
    if not found:
        return
    with transaction.atomic():
        row = User.objects.select_for_update().get(pk=user.pk)
        if _by_hand(row):  # uploaded on the website meanwhile
            return
        row.telegram_photo, image = found
        row.photo_version = (row.photo_version or 0) + 1
        row.save(update_fields=['telegram_photo', 'photo_version'])
        ProfilePhoto.objects.update_or_create(user=row, defaults={'image': image})
        SecurityEvent.objects.create(actor=row, target=row, action='profile.updated')


def _keep_pupil(student, telegram_id):
    found = _new_photo(telegram_id, PupilPhoto.objects.filter(pk=student.pk).values_list('source', flat=True).first())
    if found:
        PupilPhoto.objects.update_or_create(access_id=student.pk, defaults={'source': found[0], 'image': found[1]})


@never_cache
@require_POST
def from_telegram(request):
    teacher = teach.current_teacher(request)
    student = None if teacher else current_student(request)
    telegram_id = telegram.verified_user_id(request.POST.get('init_data', '')) if teacher or student else None
    if telegram_id is None:
        return JsonResponse({}, status=403)
    if teacher:
        _keep_teacher(teacher, telegram_id)
        version = User.objects.values_list('photo_version', flat=True).get(pk=teacher.pk)
        return JsonResponse({'url': f"{reverse('profile-photo', args=[teacher.pk])}?v={version}" if version else ''})
    _keep_pupil(student, telegram_id)
    return JsonResponse({'url': pupil_url(student)})


@require_GET
def face(request):
    """Only the pupil's own photo: the address names nobody."""
    student = current_student(request)
    image = PupilPhoto.objects.filter(pk=student.pk).values_list('image', flat=True).first() if student else None
    if image is None:
        raise Http404
    response = HttpResponse(bytes(image), content_type='image/jpeg')
    response['Cache-Control'] = 'private, no-cache'  # brothers and sisters share one phone
    return response
