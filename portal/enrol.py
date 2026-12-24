"""A guest of the app becomes a pupil (D59): one person, one player, and nothing earned is lost."""
import re
import uuid

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from academics.models import AuditEvent, Student
from academics.services import _actor
from accounts.policies import management_required
from . import play
from .models import Invite, Player, Round, TrialRequest


def digits(phone):
    return re.sub(r'\D', '', phone)[-9:]


def _words(name):
    return {word for word in re.findall(r'\w+', name.casefold()) if len(word) > 2}


def same_person(guest, student):
    """The same phone and a common name: brothers and sisters share the phone, so the phone alone proves nothing."""
    number = digits(guest.phone)
    return (len(number) == 9 and number in (digits(student.phone), digits(student.parent_contact))
        and bool(_words(guest.name) & _words(student.full_name)))


def with_matches(guests):
    """Give every guest the pupils who are probably the same person."""
    waiting = [guest for guest in guests if not guest.student_id]
    by_phone = {}
    if waiting:
        for student in Student.objects.filter(status=Student.Status.ACTIVE).order_by('full_name'):
            for number in {digits(student.phone), digits(student.parent_contact)}:
                by_phone.setdefault(number, []).append(student)
    for guest in guests:
        guest.matches = [] if guest.student_id else [
            student for student in by_phone.get(digits(guest.phone), []) if same_person(guest, student)]


@transaction.atomic
def link(*, guest_id, student, actor=None):
    """Join the guest's play to the pupil. Without an actor the pupil proved it by signing in on the guest's phone."""
    if actor is not None:
        actor = _actor(actor)
    guest = Player.objects.select_for_update(of=('self',)).get(pk=guest_id)
    if guest.student_id:
        raise ValidationError('Bu mehmon allaqachon o‘quvchiga bog‘langan.')
    if student.has_left:
        raise ValidationError('Ketgan o‘quvchiga bog‘lab bo‘lmaydi.')
    kept = Player.objects.select_for_update(of=('self',)).filter(student=student).first()
    if kept is None:
        kept = guest
        # Telegram knows a pupil by StudentAccess; a name hidden as a guest's says nothing about the pupil's real name.
        kept.student, kept.name, kept.telegram_id, kept.hidden_at = student, student.full_name, None, None
        kept.version += 1
        kept.save()
    else:
        # The pupil's own row stays, because the invitation links carry its id.
        if Invite.objects.filter(friend=guest).exists() and Invite.objects.filter(friend=kept).exists():
            raise ValidationError(f'{student.full_name} boshqa taklif bilan ham kelgan. Bu mehmonni bog‘lab bo‘lmaydi.')
        for model, field in ((Round, 'player'), (TrialRequest, 'player'), (Invite, 'friend')):
            model.objects.filter(**{field: guest}).update(**{field: kept})
        if guest.school_id and not kept.school_id:
            kept.school, kept.school_since = guest.school, guest.school_since
            kept.save(update_fields=['school', 'school_since', 'updated_at'])
        guest.delete()
    TrialRequest.objects.filter(player=kept, status__in=['new', 'called']).update(status='joined', handled_by=actor)
    if actor:
        AuditEvent.objects.create(actor=actor, action='guest.enrolled', entity='student', entity_id=student.pk,
            changes={'guest': str(guest_id)})
    return kept


def waiting_guest(value):
    """The guest whose data opens the new pupil form."""
    try:
        return Player.objects.get(pk=uuid.UUID(value), student__isnull=True)
    except (ValueError, Player.DoesNotExist):
        raise Http404 from None


def initial(guest):
    asked = TrialRequest.objects.filter(player=guest, group__status__in=['draft', 'active']).select_related('group').first()
    child = (guest.age or 0) <= Player.CHILD
    return {'full_name': guest.name, 'parent_contact' if child else 'phone': guest.phone, **({'group': asked.group} if asked else {})}


def hint(guest):
    twins = [guest]
    with_matches(twins)
    text = f'{guest.name} ilovada {play.total_xp(guest)} XP yig‘gan. Saqlasangiz, natijalari o‘quvchining o‘zida qoladi.'
    if guest.matches:
        names = ', '.join(f'{student.full_name} ({student.internal_code})' for student in guest.matches)
        text += f' Diqqat: shu raqam bilan o‘quvchi bor: {names}. O‘sha bo‘lsa, yangisini ochmang, «Qiziqqanlar»da bog‘lang.'
    return text


@management_required
@require_POST
def join(request, pk):
    """The guest is already a pupil: join the two."""
    get_object_or_404(Player, pk=pk)
    student = get_object_or_404(Student, pk=request.POST.get('student'), status=Student.Status.ACTIVE)
    try:
        link(actor=request.user, guest_id=pk, student=student)
        messages.success(request, f'{student.full_name}: ilovadagi natijalari o‘quvchi hisobiga o‘tdi.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('portal:leads')
