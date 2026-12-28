"""What an empty database in the cloud needs once: a nightly copy put back, or the first owner (D73).

There is no console there, so the owner puts the values into the Worker's secrets. A database with people in it is never touched.
"""
from datetime import date

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from accounts.models import User

from . import backup, transfer


@transaction.atomic
def first_owner(username, password):
    """The owner's code from the phone is tied to the account's id, so the id is the one in SARHAD_OWNER_MFA_KEYS."""
    if User.objects.exists():
        return False
    ids = list(settings.OWNER_MFA_KEYS)
    if len(ids) != 1:
        raise ValueError('SARHAD_OWNER_MFA_KEYS da bitta ega bo‘lsin.')
    user = User(pk=ids[0], username=username, role=User.Role.SUPERADMIN, must_change_password=True)
    user.full_clean(exclude=['password'])
    validate_password(password, user)
    user.set_password(password)
    user.save()
    return True


async def prepare(env):
    if User.objects.exists():
        return
    day = getattr(env, 'SARHAD_RESTORE_DAY', None)
    if day:
        transfer.load(await backup.read(env.BACKUP, date.fromisoformat(str(day))))
        return
    username, password = getattr(env, 'SARHAD_FIRST_OWNER', None), getattr(env, 'SARHAD_FIRST_PASSWORD', None)
    if username and password:
        first_owner(str(username), str(password))
