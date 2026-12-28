import calendar
import re
import secrets
import uuid
from datetime import date

from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone
from django.utils.crypto import salted_hmac

from accounts.services import throttled_attempt
from cloudflare.compat import advisory_lock
from academics.models import AuditEvent, Group, Student
from academics.services import STUDENT_CODE_PREFIX, _actor
from gamification.models import CoinEntry, CoinWallet, Redemption, Reward
from gamification.services import post, wallet_for
from . import notify
from .models import Invite, Player, RewardOrder, Round, StudentAccess, TrialRequest

# Owner 2026-12-26 (D70): login student0012, first password sarhad4827. The digits are random and never the login's own,
# or every pupil could open a classmate's account. Wrong guesses are limited below.
LOGIN_WORD, PASSWORD_WORD = 'student', 'sarhad'
PASSWORD_MIN = 6
PASSWORD_LOCK = 51002  # fixed advisory-lock key: two administrators never give out the same password
# A whole class may sign in from the centre's one Wi-Fi address.
LOGIN_LIMITS = {'pair': 5, 'account': 10, 'ip': 100}


def login_of(student):
    """SLC-00012 is student0012 on paper and on the screen. A code typed by hand stays as it is."""
    number = student.internal_code.removeprefix(STUDENT_CODE_PREFIX)
    return f'{LOGIN_WORD}{int(number):04d}' if re.fullmatch(r'[0-9]{5}', number) else student.internal_code


def code_of(login):
    """What the pupil typed, as the ID in the database: student12, Student 0012 and SLC-00012 are one pupil."""
    login = login.strip()
    short = re.fullmatch(LOGIN_WORD + r'\s*([0-9]{1,5})', login, re.I)
    return f'{STUDENT_CODE_PREFIX}{int(short[1]):05d}' if short else login.upper()


def _typed(password):
    """A phone keyboard likes a capital first letter: Sarhad4827 is the given password too."""
    password = password.strip()
    return password.lower() if re.fullmatch(PASSWORD_WORD + r'[0-9]{4}', password, re.I) else password


def _mark(password):
    """Tells equal passwords apart from different ones without storing them; useless without the server's key."""
    return salted_hmac('portal.given-password', password, algorithm='sha256').hexdigest()


def _first_password(student):
    """(password, mark) that no other pupil holds now. The caller has the PASSWORD_LOCK."""
    taken = set(StudentAccess.objects.filter(given_mark__isnull=False).values_list('given_mark', flat=True))
    for number in secrets.SystemRandom().sample(range(10_000), 10_000):
        digits = f'{number:04d}'
        mark = _mark(PASSWORD_WORD + digits)
        if mark not in taken and not login_of(student).endswith(digits) and len(set(digits)) > 1:
            return PASSWORD_WORD + digits, mark
    raise ValidationError('Bo‘sh parol qolmadi. Dasturchiga murojaat qiling.')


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
    advisory_lock(PASSWORD_LOCK)  # before the pupil's row, always in this order
    student = Student.objects.select_for_update().get(pk=student_id)
    if student.has_left:
        raise ValidationError('Ketgan o‘quvchiga kirish paroli berilmaydi.')
    password, mark = _first_password(student)
    StudentAccess.objects.update_or_create(student=student, defaults={
        'password': make_password(password), 'given_mark': mark, 'session_key': uuid.uuid4(), 'telegram_id': None})
    AuditEvent.objects.create(actor=actor, action='student.access', entity='student', entity_id=student.pk)
    return student, password


def group_pupils(group):
    """Who studies in the group today or will, with `access` when the password is already given."""
    return list(Student.objects.filter(status=Student.Status.ACTIVE, pk__in=group.enrollments.filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=timezone.localdate())).values('student')).select_related('access').order_by('full_name', 'pk'))


@transaction.atomic
def give_group_access(*, actor, group):
    """[(student, password)] for those who have none yet. A password in use is never changed here."""
    actor = _actor(actor)
    Group.objects.select_for_update().get(pk=group.pk)  # a second press waits, then finds nobody left
    return [give_access(actor=actor, student_id=student.pk) for student in group_pupils(group) if not hasattr(student, 'access')]


def change_password(*, student, old, new, ip):
    """Returns (access or None, throttled). Other phones are signed out; this one goes on with the new key."""
    new = _typed(new)
    if len(new) < PASSWORD_MIN or len(set(new)) < 3:
        raise ValidationError(f'Yangi parol kamida {PASSWORD_MIN} ta belgi va har xil harf yoki raqam bo‘lsin.')
    if new.casefold() in (login_of(student).casefold(), student.internal_code.casefold()):
        raise ValidationError('Yangi parol loginingizga o‘xshamasin.')
    if new == _typed(old):
        raise ValidationError('Yangi parol eskisidan boshqacha bo‘lsin.')
    if re.fullmatch(PASSWORD_WORD + r'[0-9]{4}', new):  # it may be another pupil's, and saying so would give it away
        raise ValidationError('«sarhad» va 4 ta raqam bo‘lmasin, o‘zingiz boshqa parol o‘ylab toping.')

    def check(now):
        access = StudentAccess.objects.select_for_update().get(pk=student.pk)
        if not check_password(_typed(old), access.password):
            return None
        access.password, access.given_mark, access.session_key = make_password(new), None, uuid.uuid4()
        access.save(update_fields=['password', 'given_mark', 'session_key', 'updated_at'])
        return access
    return throttled_attempt(student.internal_code, ip, check, scope='student:', limits=LOGIN_LIMITS)


def sign_in(*, code, password, ip, telegram_id=None):
    """Returns (access or None, throttled)."""
    code, password = code_of(code), _typed(password)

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
