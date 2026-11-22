import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        SUPERADMIN = 'SUPERADMIN', 'Superadmin'
        ADMIN = 'ADMIN', 'Administrator'
        TEACHER = 'TEACHER', 'O‘qituvchi'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.TEACHER)
    session_version = models.PositiveIntegerField(default=1)
    must_change_password = models.BooleanField(default=True)
    last_mfa_step = models.BigIntegerField(default=-1)

    class Meta:
        constraints = [models.CheckConstraint(
            condition=models.Q(role__in=['SUPERADMIN', 'ADMIN', 'TEACHER']),
            name='valid_user_role',
        )]


class SecurityEvent(models.Model):
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT, related_name='+')
    target = models.ForeignKey(User, null=True, on_delete=models.PROTECT, related_name='+')
    action = models.CharField(max_length=40)
    reason = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class LoginThrottle(models.Model):
    # Hash only: no raw usernames or IPs in this operational table.
    key = models.CharField(max_length=64, unique=True)
    failures = models.PositiveSmallIntegerField(default=0)
    blocked_until = models.DateTimeField(null=True)
    updated_at = models.DateTimeField(auto_now=True)
