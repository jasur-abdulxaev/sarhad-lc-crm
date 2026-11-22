from datetime import timedelta
from hmac import compare_digest
import re

import pyotp

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import LoginThrottle, SecurityEvent, User
from .policies import is_management


def _keys(username, ip):
    return [salted_hmac('login-throttle', value).hexdigest() for value in (
        'account:' + username, 'ip:' + ip,
    )]


def _confirm_owner_factor(user, mfa_code, now):
    backend = user.backend
    user = User.objects.select_for_update().get(pk=user.pk)
    seed = settings.OWNER_MFA_KEYS.get(str(user.pk))
    if not user.is_active or user.role != User.Role.SUPERADMIN or not seed or not re.fullmatch(r'[0-9]{6}', mfa_code):
        return None
    totp = pyotp.TOTP(seed)
    step = totp.timecode(now)
    for offset in (0, -1, 1):
        matched_step = step + offset
        if matched_step > user.last_mfa_step and compare_digest(totp.at(now, counter_offset=offset), mfa_code):
            user.last_mfa_step = matched_step
            user.save(update_fields=['last_mfa_step'])
            user.backend = backend
            return user
    return None


@transaction.atomic
def attempt_login(request, username, password, mfa_code=''):
    # Lock in a stable order; limits shared by every worker via PostgreSQL.
    buckets = []
    for key in sorted(_keys(username, request.META.get('REMOTE_ADDR', 'unknown'))):
        LoginThrottle.objects.get_or_create(key=key)
        buckets.append(LoginThrottle.objects.select_for_update().get(key=key))
    now = timezone.now()
    if any(b.blocked_until and b.blocked_until > now for b in buckets):
        return None, True
    user = authenticate(request, username=username, password=password)
    if user is not None and user.role == User.Role.SUPERADMIN and settings.OWNER_MFA_REQUIRED:
        user = _confirm_owner_factor(user, mfa_code, now)
    for bucket in buckets:
        if bucket.blocked_until and bucket.blocked_until <= now:
            bucket.failures = 0
            bucket.blocked_until = None
        if user is None:
            bucket.failures += 1
            if bucket.failures >= 5:
                bucket.blocked_until = now + timedelta(minutes=15)
        else:
            bucket.failures = 0
            bucket.blocked_until = None
        bucket.save()
    return user, False


@transaction.atomic
def create_staff(*, actor, username, first_name, role, password):
    actor = User.objects.select_for_update().get(pk=actor.pk)
    if not is_management(actor):
        raise PermissionDenied
    allowed = [User.Role.TEACHER]
    if actor.role == User.Role.SUPERADMIN:
        allowed.append(User.Role.ADMIN)
    if role not in allowed:
        raise PermissionDenied
    user = User(username=username, first_name=first_name, role=role)
    user.full_clean(exclude=['password'])
    validate_password(password, user)
    user.set_password(password)
    user.save()
    SecurityEvent.objects.create(actor=actor, target=user, action='staff.created')
    return user


@transaction.atomic
def change_account_state(*, actor, target_id, active, reason):
    # Lock owner rows first: concurrent attempts cannot disable the last owner.
    list(User.objects.select_for_update().filter(role=User.Role.SUPERADMIN).order_by('pk'))
    actor = User.objects.select_for_update().get(pk=actor.pk)
    target = User.objects.select_for_update().get(pk=target_id)
    _require_manage_target(actor, target)
    if not reason.strip():
        raise ValidationError('Sababni kiriting.')
    if target.role == User.Role.SUPERADMIN and not active:
        if User.objects.filter(role=User.Role.SUPERADMIN, is_active=True).count() <= 1:
            raise ValidationError('Oxirgi faol superadminni bloklab bo‘lmaydi.')
    target.is_active = active
    target.session_version += 1
    target.save(update_fields=['is_active', 'session_version'])
    SecurityEvent.objects.create(actor=actor, target=target, action='staff.state', reason=reason)


def _require_manage_target(actor, target):
    if not is_management(actor):
        raise PermissionDenied
    if actor.role == User.Role.ADMIN and target.role != User.Role.TEACHER:
        raise PermissionDenied


@transaction.atomic
def reset_password(*, actor, target_id, password):
    actor = User.objects.select_for_update().get(pk=actor.pk)
    target = User.objects.select_for_update().get(pk=target_id)
    _require_manage_target(actor, target)
    validate_password(password, target)
    target.set_password(password)
    target.must_change_password = True
    target.session_version += 1
    target.save(update_fields=['password', 'must_change_password', 'session_version'])
    SecurityEvent.objects.create(actor=actor, target=target, action='staff.password_reset')
