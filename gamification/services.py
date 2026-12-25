import hashlib
import json
from datetime import timedelta
from uuid import UUID

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import AuditEvent, Enrollment, Group, Student, TeachingAssignment
from academics.services import Conflict, _actor, _version
from .models import CoinCategory, CoinEntry, CoinRequest, CoinWallet, Redemption, Reward

MAX_COIN = 10**9  # Technical bound for corrections, deductions and redemptions.
MAX_AWARD = 100  # D36: one award gives at most 100 coins; there is still no daily total cap.


def amount_check(amount, signed=False):
    if type(amount) is not int or abs(amount) > MAX_COIN or (amount == 0 if signed else amount <= 0):
        raise ValidationError('Coin butun son bo‘lsin: 1–1 000 000 000 (tuzatish manfiy ham bo‘lishi mumkin).')


def reason_check(reason):
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 300:
        raise ValidationError('Sabab kerak, ko‘pi bilan 300 belgi.')


def previous(actor, operation, key, payload, model):
    try:
        key = UUID(str(key))
    except (ValueError, TypeError, AttributeError):
        raise ValidationError('Amal kaliti noto‘g‘ri.') from None
    fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
    record = CoinRequest.objects.filter(actor=actor, operation=operation, key=key).first()
    if record and record.payload_hash != fingerprint:
        raise Conflict('Bu kalit boshqa ma’lumot uchun ishlatilgan.')
    return key, fingerprint, model.objects.get(pk=record.result_id) if record else None


def finish(actor, operation, key, fingerprint, obj, changes, reason):
    CoinRequest.objects.create(actor=actor, operation=operation, key=key, payload_hash=fingerprint, result_id=obj.pk)
    AuditEvent.objects.create(actor=actor, action='coin.' + operation, entity=obj._meta.model_name,
        entity_id=obj.pk, changes=changes, reason=reason)
    return obj


def wallet_for(student_id):
    Student.objects.select_for_update().get(pk=student_id)
    wallet, _ = CoinWallet.objects.get_or_create(student_id=student_id)
    return wallet


def post(wallet, *, actor, amount, kind, reason, group_id=None, category=None, reversal_of=None):
    before = wallet.balance
    wallet.balance += amount
    wallet.save(update_fields=['balance'])
    entry = CoinEntry.objects.create(wallet=wallet, actor=actor, amount=amount, kind=kind, reason=reason,
        group_id=group_id, category=category, category_name=category.name if category else '', reversal_of=reversal_of)
    return entry, {'amount': amount, 'before': before, 'after': wallet.balance}


def award(*, actor, group_id, student_id, amount, key, category_id=None, reason=''):
    return _change_group_coins(actor=actor, group_id=group_id, student_id=student_id, amount=amount,
        key=key, category_id=category_id, reason=reason, deduction=False)


def deduct(*, actor, group_id, student_id, amount, key, reason):
    return _change_group_coins(actor=actor, group_id=group_id, student_id=student_id, amount=amount,
        key=key, reason=reason, deduction=True)


@transaction.atomic
def _change_group_coins(*, actor, group_id, student_id, amount, key, reason, deduction, category_id=None):
    # Teacher actor locks come AFTER group locks, matching P2 assignment writers
    # (group -> teacher). Management actors follow their existing actor -> group order.
    if actor.role == User.Role.TEACHER:
        group = Group.objects.select_for_update().filter(pk=group_id).first()
        if group is None:
            raise Http404
        # Keep role/active updates blocked while allowing FK references from
        # concurrent payroll journals (FOR KEY SHARE).
        actor = User.objects.select_for_update(no_key=True).get(pk=actor.pk)
    else:
        actor = _actor(actor)
        group = Group.objects.select_for_update().get(pk=group_id)
    if not actor.is_active or actor.role not in ('TEACHER', 'ADMIN', 'SUPERADMIN'):
        raise PermissionDenied
    if actor.role == 'TEACHER':
        today = tashkent_today()
        if not (group.status == 'active' and group.start_date <= today and (not group.end_date or group.end_date >= today)
                and TeachingAssignment.objects.filter(group=group, teacher=actor, start_date__lte=today).filter(
                    Q(end_date__isnull=True) | Q(end_date__gte=today)).exists()):
            raise Http404
        if not Enrollment.objects.filter(group=group, student_id=student_id, student__status='active',
            join_date__lte=today).filter(Q(leave_date__isnull=True) | Q(leave_date__gte=today)).exists():
            raise Http404
    payload = dict(group_id=str(group_id), student_id=str(student_id), amount=amount, reason=reason,
        category_id=str(category_id) if category_id else None)
    operation = 'deduct' if deduction else 'award'
    key, fingerprint, result = previous(actor, operation, key, payload, CoinEntry)
    if result:
        return result
    amount_check(amount)
    if not deduction and amount > MAX_AWARD:
        raise ValidationError(f'Bir martada ko‘pi bilan {MAX_AWARD} coin berish mumkin.')
    if deduction or reason != '':
        reason_check(reason)
    # Request-rate protection only: this does not limit daily coin totals.
    if actor.role == 'TEACHER' and CoinEntry.objects.filter(actor=actor, kind__in=['earn', 'deduction'],
            created_at__gte=timezone.now() - timedelta(minutes=1)).count() >= 60:
        raise ValidationError('So‘rovlar juda tez. Bir daqiqadan keyin qayta urinib ko‘ring.')
    wallet = wallet_for(student_id)
    student = Student.objects.get(pk=student_id)
    today = tashkent_today()
    if actor.role == 'TEACHER' and not TeachingAssignment.objects.filter(group=group, teacher=actor,
            start_date__lte=today).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)).exists():
        raise Http404
    if (student.status != 'active' or group.status != 'active' or not Enrollment.objects.filter(
        group=group, student=student, join_date__lte=today).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=today)).exists()):
        raise ValidationError('Faol guruh va uning faol o‘quvchisi kerak.')
    if group.start_date > today or (group.end_date and group.end_date < today):
        raise ValidationError('Guruh bu sanada faol emas.')
    category = CoinCategory.objects.select_for_update().get(pk=category_id) if category_id else None
    if category and not category.is_active:
        raise ValidationError('Bu sabab kategoriyasi arxivlangan.')
    if deduction and amount > wallet.balance:
        raise ValidationError(f'Mumkin emas: o‘quvchida {max(wallet.balance, 0)} coin bor, {amount} coin ayirib bo‘lmaydi.')
    entry, changes = post(wallet, actor=actor, amount=-amount if deduction else amount,
        kind=CoinEntry.Kind.DEDUCTION if deduction else CoinEntry.Kind.EARN, reason=reason,
        group_id=group.pk, category=category)
    from portal import notify
    notify.coins_changed(student.pk, entry.amount, wallet.balance)
    return finish(actor, operation, key, fingerprint, entry, changes, reason)


@transaction.atomic
def reverse_award(*, actor, entry_id, reason, key):
    actor = _actor(actor)
    payload = dict(entry_id=str(entry_id), reason=reason)
    key, fingerprint, result = previous(actor, 'reverse', key, payload, CoinEntry)
    if result:
        return result
    reason_check(reason)
    original = CoinEntry.objects.get(pk=entry_id)
    wallet = wallet_for(original.wallet_id)
    if original.kind not in (CoinEntry.Kind.EARN, CoinEntry.Kind.DEDUCTION) or CoinEntry.objects.filter(reversal_of=original).exists():
        raise ValidationError('Faqat avval qaytarilmagan coin berish yoki ayirish amalini qaytarish mumkin.')
    entry, changes = post(wallet, actor=actor, amount=-original.amount, kind='reversal', reason=reason,
        group_id=original.group_id, reversal_of=original)
    return finish(actor, 'reverse', key, fingerprint, entry, changes, reason)


@transaction.atomic
def adjust(*, actor, student_id, amount, reason, key):
    actor = _actor(actor)
    payload = dict(student_id=str(student_id), amount=amount, reason=reason)
    key, fingerprint, result = previous(actor, 'adjust', key, payload, CoinEntry)
    if result:
        return result
    amount_check(amount, signed=True)
    reason_check(reason)
    wallet = wallet_for(student_id)
    if amount < 0 and wallet.balance + amount < 0:
        raise ValidationError('Qo‘lda tuzatish balansni manfiy qilmaydi; xato award uchun reversal ishlating.')
    entry, changes = post(wallet, actor=actor, amount=amount, kind='admin_adjustment', reason=reason)
    return finish(actor, 'adjust', key, fingerprint, entry, changes, reason)


@transaction.atomic
def redeem(*, actor, student_id, reward_id, quantity, reason, key):
    actor = _actor(actor)
    payload = dict(student_id=str(student_id), reward_id=str(reward_id), quantity=quantity, reason=reason)
    key, fingerprint, result = previous(actor, 'redeem', key, payload, Redemption)
    if result:
        return result
    amount_check(quantity)
    reason_check(reason)
    wallet = wallet_for(student_id)
    if Student.objects.get(pk=student_id).has_left:
        raise ValidationError('O‘quvchi ketgan: coinlari muzlatilgan. Avval holatini «Faol» qiling.')
    reward = Reward.objects.select_for_update().get(pk=reward_id)
    cost = reward.coin_price * quantity
    if not reward.is_active or reward.stock < quantity or wallet.balance < cost:
        raise ValidationError('Sovg‘a faol emas, qoldiq yoki coin yetarli emas.')
    reward.stock -= quantity
    reward.version += 1
    reward.save(update_fields=['stock', 'version', 'updated_at'])
    entry, changes = post(wallet, actor=actor, amount=-cost, kind='redeem', reason=reason)
    redemption = Redemption.objects.create(reward=reward, entry=entry, quantity=quantity,
        unit_price=reward.coin_price, reward_name=reward.name)
    return finish(actor, 'redeem', key, fingerprint, redemption, {**changes, 'stock_after': reward.stock}, reason)


@transaction.atomic
def cancel_redemption(*, actor, redemption_id, reason, key):
    actor = _actor(actor)
    payload = dict(redemption_id=str(redemption_id), reason=reason)
    key, fingerprint, result = previous(actor, 'cancel', key, payload, CoinEntry)
    if result:
        return result
    reason_check(reason)
    redemption = Redemption.objects.select_related('entry').get(pk=redemption_id)
    wallet = wallet_for(redemption.entry.wallet_id)
    reward = Reward.objects.select_for_update().get(pk=redemption.reward_id)
    if CoinEntry.objects.filter(reversal_of=redemption.entry).exists():
        raise ValidationError('Bu topshirish allaqachon bekor qilingan.')
    reward.stock += redemption.quantity
    reward.version += 1
    reward.save(update_fields=['stock', 'version', 'updated_at'])
    entry, changes = post(wallet, actor=actor, amount=-redemption.entry.amount, kind='reversal',
        reason=reason, reversal_of=redemption.entry)
    from portal import notify
    notify.order_cancelled(redemption, wallet.balance)
    return finish(actor, 'cancel', key, fingerprint, entry, {**changes, 'stock_after': reward.stock}, reason)


@transaction.atomic
def save_catalog(*, actor, model, data, key, pk=None, expected_version=None, reason):
    actor = _actor(actor)
    if model not in (Reward, CoinCategory):
        raise ValidationError('Noto‘g‘ri katalog.')
    reason_check(reason)
    payload = dict(model=model._meta.model_name, data=data, pk=str(pk) if pk else None,
        expected_version=expected_version, reason=reason)
    operation = 'catalog-' + model._meta.model_name
    key, fingerprint, result = previous(actor, operation, key, payload, model)
    if result:
        return result
    obj = model.objects.select_for_update().get(pk=pk) if pk else model()
    if pk:
        _version(obj, expected_version)
    allowed = {'name', 'is_active', 'stock', 'coin_price'} if model == Reward else {'name', 'is_active', 'suggested_amount'}
    if set(data) - allowed:
        raise ValidationError('Noma’lum maydon.')
    before = {field: getattr(obj, field) for field in allowed}
    for field, value in data.items():
        setattr(obj, field, value)
    obj.full_clean()
    if pk:
        obj.version += 1
    obj.save()
    return finish(actor, operation, key, fingerprint, obj,
        {'before': before, 'after': {field: getattr(obj, field) for field in allowed}}, reason)
