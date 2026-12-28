"""Reward for bringing a friend (D57, D65): everybody's own link, the friend's arrival and the payment by management.

A guest gets full lives at once when the friend joins the app. Coins and gifts are only for pupils of Sarhad.

Coins are given only when the friend has become a pupil and studies in a group today. Nothing is paid automatically.
"""
import re
import uuid

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from academics.lessons import tashkent_today
from academics.models import AuditEvent, Enrollment, Student
from academics.services import _actor
from accounts.policies import management_required
from gamification.models import CoinWallet, Reward
from gamification.services import adjust
from . import awards, notify
from .enrol import digits as _digits
from .models import Invite, InviteOffer, Player
from .play import HALVES
from .rating import short_name
from .views import _context, guest_page, student_required

DEFAULT = 2  # the owner's choice (D86, 1 before); management can change it
MAX = 1000
REASON = 'Taklif'  # the pupil's coin history recognises the reward by this word
SHOWN = 50


def amount():
    return InviteOffer.objects.values_list('amount', flat=True).first() or DEFAULT


def inviter_of(value):
    """The player whose link was opened; None for a broken link or a pupil who does not study now."""
    try:
        pk = uuid.UUID(value or '')
    except ValueError:
        return None
    return Player.objects.select_related('student').filter(
        Q(student__isnull=True) | Q(student__status=Student.Status.ACTIVE), pk=pk).first()


def name_of(inviter):
    return short_name(inviter.student.full_name if inviter.student_id else inviter.name)


def came(friend, inviter):
    """A pupil waits for coins until the friend studies here; a guest's lives are full again at once."""
    if inviter.student_id:
        Invite.objects.create(friend=friend, inviter=inviter.student, amount=amount())
    elif _digits(friend.phone) != _digits(inviter.phone):  # not the same person once more
        Player.objects.filter(pk=inviter.pk).update(lives=HALVES, lives_at=None)
        notify.friend_came(inviter, short_name(friend.name))


def link_of(request, player):
    return request.build_absolute_uri(f"{reverse('portal:join')}?friend={player.pk}")


def _studying():
    today = tashkent_today()
    return Student.objects.filter(status=Student.Status.ACTIVE, pk__in=Enrollment.objects.filter(join_date__lte=today).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=today)).values('student'))


def with_matches(rows):
    """Give every unpaid invite the new pupils who have the friend's phone number, their own or a parent's."""
    rows = list(rows)
    waiting = [row for row in rows if not row.paid_at]
    by_phone, new = {}, []
    if waiting:
        taken = Invite.objects.filter(student__isnull=False).values('student')
        new = list(_studying().filter(created_at__gte=min(row.created_at for row in waiting)).exclude(pk__in=taken))
        for student in new:
            for phone in {_digits(student.phone), _digits(student.parent_contact)}:
                if len(phone) == 9:
                    by_phone.setdefault(phone, []).append(student)
    for row in rows:
        # A friend who is already joined to a pupil needs no guess by phone.
        known = [student for student in new if student.pk == row.friend.student_id] if row.friend.student_id else None
        row.matches = [] if row.paid_at else [student for student in (by_phone.get(_digits(row.friend.phone), []) if known is None else known)
            if student.created_at >= row.created_at and student.pk != row.inviter_id]
    return rows


def ready_count():
    return sum(bool(row.matches) for row in with_matches(Invite.objects.filter(paid_at__isnull=True).select_related('friend')))


@transaction.atomic
def pay(*, actor, invite_id, code):
    """Give the promised coins once. `code` is the ID of the pupil the friend became."""
    row = Invite.objects.select_for_update(of=('self',)).select_related('friend', 'inviter').get(pk=invite_id)
    if row.paid_at:
        return row
    actor = _actor(actor)
    student = Student.objects.filter(internal_code__iexact=code.strip()).first()
    if student is None:
        raise ValidationError('Bunday ID li o‘quvchi topilmadi.')
    if student.pk == row.inviter_id:
        raise ValidationError('Bu taklif qilgan o‘quvchining o‘zi. Do‘stining ID sini yozing.')
    if student.created_at < row.created_at:
        raise ValidationError(f'{student.full_name} taklifdan oldin ham bizning o‘quvchimiz bo‘lgan.')
    if Invite.objects.filter(student=student).exists():
        raise ValidationError(f'{student.full_name} uchun coin allaqachon berilgan.')
    if not _studying().filter(pk=student.pk).exists():
        raise ValidationError(f'{student.full_name} hali guruhda o‘qimayapti. Darsi boshlangach, coin bering.')
    if row.inviter.status != Student.Status.ACTIVE:
        raise ValidationError(f'{row.inviter.full_name} hozir faol o‘quvchi emas.')
    adjust(actor=actor, student_id=row.inviter_id, amount=row.amount, key=uuid.uuid5(row.pk, 'invite'),
        reason=f'{REASON}: {short_name(student.full_name)} o‘quvchi bo‘ldi')
    row.student, row.paid_at, row.paid_by = student, timezone.now(), actor
    row.version += 1
    row.save()
    AuditEvent.objects.create(actor=actor, action='invite.paid', entity='invite', entity_id=row.pk,
        changes={'inviter': str(row.inviter_id), 'student': str(student.pk), 'amount': row.amount})
    notify.friend_enrolled(row.inviter_id, short_name(student.full_name), row.amount, CoinWallet.objects.get(pk=row.inviter_id).balance)
    return row


@require_GET
@guest_page('guest_friends')
@student_required
def index(request):
    """The pupil's own link and what became of the friends."""
    player = Player.objects.get_or_create(student=request.student, defaults={'name': request.student.full_name})[0]
    rows = request.student.invites.select_related('friend')
    gift = Reward.objects.filter(is_active=True, stock__gt=0, coin_price__lte=amount()).order_by('-coin_price', 'name').first()
    return render(request, 'portal/friends.html', _context(request.student, tab='profile', amount=amount(), badge=next(row for row in awards.of(player)['centre'] if row['what'] == 'joined'), rows=rows[:SHOWN], gift=gift,
        link=link_of(request, player)))


def _back():
    return redirect(f"{reverse('portal:leads')}?show=invites")


@management_required
@require_POST
def give(request, pk):
    get_object_or_404(Invite, pk=pk)
    try:
        row = pay(actor=request.user, invite_id=pk, code=request.POST.get('code', ''))
        messages.success(request, f'{row.inviter.full_name}: {row.amount} coin berildi.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return _back()


@management_required
@require_POST
def offer(request):
    text = request.POST.get('amount', '')
    value = int(text) if re.fullmatch(r'[0-9]{1,4}', text) else 0
    if not 1 <= value <= MAX:
        messages.error(request, f'Coin 1 dan {MAX} gacha butun son bo‘lsin.')
        return _back()
    before = amount()
    if value != before:
        with transaction.atomic():
            InviteOffer.objects.create(amount=value, set_by=request.user)
            AuditEvent.objects.create(actor=request.user, action='invite.offer', entity='inviteoffer', entity_id=uuid.uuid4(),
                changes={'before': before, 'after': value})
    messages.success(request, f'Endi har bir yangi do‘st uchun {value} coin.')
    return _back()
