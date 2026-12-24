import calendar
import secrets
import uuid
from datetime import date

from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from accounts.services import throttled_attempt
from academics.models import AuditEvent, Student
from academics.services import _actor
from gamification.models import CoinEntry, CoinWallet, Redemption, Reward
from gamification.services import post, wallet_for
from . import notify
from .models import Invite, Player, RewardOrder, Round, StudentAccess, TrialRequest

# No 0/o, 1/l/i: pupils copy the password from paper.
ALPHABET = 'abcdefghjkmnpqrstuvwxyz23456789'
PASSWORD_LENGTH = 8
# A whole class may sign in from the centre's one Wi-Fi address.
LOGIN_LIMITS = {'pair': 5, 'account': 20, 'ip': 100}


def month_after(day):
    year, month = (day.year + 1, 1) if day.month == 12 else (day.year, day.month + 1)
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def freeze_ends(student):
    """The day frozen coins expire, or None while the pupil studies here."""
    return month_after(student.left_on or timezone.localdate()) if student.has_left else None


@transaction.atomic
def give_access(*, actor, student_id):
    """Create or reset a pupil's Mini App password. The plain password is returned once and never stored."""
    actor = _actor(actor)
    student = Student.objects.select_for_update().get(pk=student_id)
    if student.has_left:
        raise ValidationError('Ketgan o‘quvchiga kirish paroli berilmaydi.')
    password = ''.join(secrets.choice(ALPHABET) for _ in range(PASSWORD_LENGTH))
    StudentAccess.objects.update_or_create(student=student, defaults={
        'password': make_password(password), 'session_key': uuid.uuid4(), 'telegram_id': None})
    AuditEvent.objects.create(actor=actor, action='student.access', entity='student', entity_id=student.pk)
    return student, password


def sign_in(*, code, password, ip, telegram_id=None):
    """Returns (access or None, throttled)."""
    code = code.strip().upper()

    def check(now):
        access = StudentAccess.objects.select_for_update().filter(student__internal_code=code).first()
        if access is None:
            make_password(password)  # same work for an unknown ID
            return None
        if not check_password(password, access.password):
            return None
        if telegram_id:
            access.telegram_id = telegram_id
            access.save(update_fields=['telegram_id', 'updated_at'])
        return access
    return throttled_attempt(code, ip, check, scope='student:', limits=LOGIN_LIMITS)


@transaction.atomic
def order_reward(*, student_id, reward_id, key):
    """The pupil spends coins now; the administrator hands the reward over later or cancels."""
    wallet = wallet_for(student_id)
    done = RewardOrder.objects.filter(key=key).select_related('redemption__entry').first()
    if done:
        if done.redemption.entry.wallet_id != wallet.pk or done.redemption.reward_id != reward_id:
            raise ValidationError('Sahifani yangilab, qayta urinib ko‘ring.')
        return done
    student = Student.objects.get(pk=student_id)
    if student.status != Student.Status.ACTIVE:
        raise ValidationError('Coinlaringiz hozir muzlatilgan. Markaz administratoriga murojaat qiling.')
    reward = Reward.objects.select_for_update().get(pk=reward_id)
    if not reward.is_active or reward.stock < 1:
        raise ValidationError('Bu sovg‘a tugagan. Boshqasini tanlang.')
    if wallet.balance < reward.coin_price:
        raise ValidationError(f'Coin yetarli emas: yana {reward.coin_price - wallet.balance} coin kerak.')
    reward.stock -= 1
    reward.version += 1
    reward.save(update_fields=['stock', 'version', 'updated_at'])
    entry, _ = post(wallet, actor=None, amount=-reward.coin_price, kind=CoinEntry.Kind.REDEEM,
        reason='Mini App orqali buyurtma')
    redemption = Redemption.objects.create(reward=reward, entry=entry, quantity=1,
        unit_price=reward.coin_price, reward_name=reward.name)
    return RewardOrder.objects.create(redemption=redemption, key=key)


def pending_orders():
    return RewardOrder.objects.filter(delivered_at__isnull=True, redemption__entry__reversal__isnull=True)


@transaction.atomic
def deliver(*, actor, order_id):
    actor = _actor(actor)
    # Same wallet lock as cancel_redemption, so an order is never both delivered and refunded.
    wallet_for(Redemption.objects.values_list('entry__wallet_id', flat=True).get(pk=order_id))
    order = RewardOrder.objects.select_for_update().get(pk=order_id)
    if order.delivered_at:
        return order
    if CoinEntry.objects.filter(reversal_of__redemption=order_id).exists():
        raise ValidationError('Bu buyurtma bekor qilingan.')
    order.delivered_at, order.delivered_by = timezone.now(), actor
    order.save(update_fields=['delivered_at', 'delivered_by'])
    AuditEvent.objects.create(actor=actor, action='coin.deliver', entity='redemption', entity_id=order.pk)
    notify.order_delivered(order.redemption)
    return order


def erase(guest):
    """Delete a guest (locked by the caller) with everything they left."""
    for rows in (Round, TrialRequest):
        rows.objects.filter(player=guest).delete()
    if Invite.objects.filter(friend=guest, paid_at__isnull=False).exists():
        # The row explains a pupil's coins, so it stays without the person.
        Player.objects.filter(pk=guest.pk).update(name='O‘chirilgan', phone='', age=None, gender='', telegram_id=None, school=None,
            session_key=uuid.uuid4(), hidden_at=timezone.now())
        return
    Invite.objects.filter(friend=guest).delete()
    guest.delete()


@transaction.atomic
def _forget(pk, limit):
    guest = Player.objects.select_for_update(of=('self',)).filter(pk=pk, student__isnull=True).first()
    if guest is None or (guest.seen_on and guest.seen_on >= limit):  # came back or became a pupil meanwhile
        return 0
    erase(guest)
    return 1


def forget_guests():
    """Daily job (D61): a guest who has not opened the app for a year is deleted with everything they left.

    Pupils are never touched, nor a friend for whom coins were paid: that row explains the pupil's coins.
    """
    today = timezone.localdate()
    limit = today.replace(year=today.year - 1, day=min(today.day, 28) if today.month == 2 else today.day)
    old = Player.objects.filter(student__isnull=True).filter(
        Q(seen_on__lt=limit) | Q(seen_on__isnull=True, created_at__date__lt=limit)).exclude(
        Exists(Round.objects.filter(player=OuterRef('pk'), day__gte=limit))).exclude(
        Exists(Invite.objects.filter(friend=OuterRef('pk'), paid_at__isnull=False)))
    return sum(_forget(pk, limit) for pk in list(old.values_list('pk', flat=True)))


def expire_frozen_coins():
    """Daily job: take the coins of pupils who left a month ago and did not return. History stays."""
    # Pupils who left before the field existed get a full month from today.
    for student in Student.objects.filter(status__in=['left', 'archived'], left_on__isnull=True):
        Student.objects.filter(pk=student.pk, left_on__isnull=True).update(left_on=timezone.localdate())
    expired = 0
    for pk in CoinWallet.objects.filter(balance__gt=0, student__status__in=['left', 'archived'],
            student__left_on__isnull=False).values_list('pk', flat=True):
        with transaction.atomic():
            wallet = wallet_for(pk)
            student = Student.objects.get(pk=pk)  # locked by wallet_for: a return to class wins or waits
            if wallet.balance <= 0 or not student.has_left or timezone.localdate() < freeze_ends(student):
                continue
            post(wallet, actor=None, amount=-wallet.balance, kind=CoinEntry.Kind.EXPIRED,
                reason='O‘quvchi ketganidan keyin 1 oy ichida qaytmadi')
            expired += 1
    return expired
