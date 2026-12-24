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


# Failure limits per 15-minute window. The pair (username + IP) bucket stops
# guessing one account from one place. The wider account and IP buckets stop
# distributed guessing and password spraying, but their higher limits keep a
# few mistyped passwords on a shared office IP from locking out every staff member.
THROTTLE_WINDOW = timedelta(minutes=15)
THROTTLE_LIMITS = {'pair': 5, 'account': 20, 'ip': 30}
# Buckets reset by a successful login. The IP bucket is not: one valid account
# must not let its holder clear the counter while spraying other usernames.
RESET_ON_SUCCESS = {'pair', 'account'}


def _keys(username, ip, scope=''):
    values = {'pair': f'{scope}pair:{username}\x00{ip}', 'account': f'{scope}account:{username}', 'ip': f'{scope}ip:{ip}'}
    return {salted_hmac('login-throttle', value).hexdigest(): kind for kind, value in values.items()}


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


def attempt_login(request, username, password, mfa_code=''):
    def check(now):
        user = authenticate(request, username=username, password=password)
        if user is not None and user.role == User.Role.SUPERADMIN and settings.OWNER_MFA_REQUIRED:
            user = _confirm_owner_factor(user, mfa_code, now)
        return user
    return throttled_attempt(username, request.META.get('REMOTE_ADDR', 'unknown'), check)


@transaction.atomic
def throttled_attempt(username, ip, check, scope='', limits=THROTTLE_LIMITS):
    """Run check(now) unless this caller is blocked. Returns (result or None, throttled)."""
    # Lock in a stable order; limits shared by every worker via PostgreSQL.
    keys = _keys(username, ip, scope)
    buckets = []
    for key in sorted(keys):
        LoginThrottle.objects.get_or_create(key=key)
        buckets.append((keys[key], LoginThrottle.objects.select_for_update().get(key=key)))
    now = timezone.now()
    if any(b.blocked_until and b.blocked_until > now for _, b in buckets):
        return None, True
    user = check(now)
    for kind, bucket in buckets:
        # A counter older than the window starts again, so slow mistakes never add up to a block.
        if (bucket.blocked_until and bucket.blocked_until <= now) or (
                not bucket.blocked_until and bucket.updated_at and bucket.updated_at <= now - THROTTLE_WINDOW):
            bucket.failures = 0
            bucket.blocked_until = None
        if user is None:
            bucket.failures = min(bucket.failures + 1, 32767)
            if bucket.failures >= limits[kind]:
                bucket.blocked_until = now + THROTTLE_WINDOW
        elif kind in RESET_ON_SUCCESS:
            bucket.failures = 0
            bucket.blocked_until = None
        else:
            continue
        bucket.save()
    return user, False


def prune_login_throttles(now=None):
    """Delete counters that are neither blocking nor inside the current window."""
    now = now or timezone.now()
    return LoginThrottle.objects.filter(
        updated_at__lt=now - THROTTLE_WINDOW,
    ).exclude(blocked_until__gt=now).delete()[0]


@transaction.atomic
def create_staff(*, actor, username, first_name, role, password, percentage=None):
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
    if role == User.Role.TEACHER and percentage is not None:
        from reporting.payroll import set_rate
        set_rate(actor=actor, teacher_id=user.pk, percentage=percentage, key=user.pk)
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


def square_photo(upload, size=256):
    """Decode, crop to a centred square, re-encode as JPEG. Strips EXIF (incl. GPS) and anything non-image."""
    if settings.CLOUDFLARE:
        from cloudflare.images import square_photo as cloudflare_photo
        return cloudflare_photo(upload, size)
    from io import BytesIO

    from PIL import Image, ImageOps

    try:
        # Only what phones and browsers produce: fewer decoders reachable from an upload (D44).
        with Image.open(upload, formats=('JPEG', 'PNG', 'WEBP')) as img:
            if img.width * img.height > 40_000_000:
                raise ValidationError('Rasm o‘lchami juda katta.')
            img = ImageOps.exif_transpose(img).convert('RGB')
            img = ImageOps.fit(img, (size, size), Image.Resampling.LANCZOS)
            out = BytesIO()
            img.save(out, 'JPEG', quality=85, optimize=True)
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValidationError('Rasmni o‘qib bo‘lmadi. Boshqa rasm tanlang.') from exc
    return out.getvalue()
