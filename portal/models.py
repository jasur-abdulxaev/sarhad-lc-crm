import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q

from academics.models import Student
from gamification.models import Redemption, Reward


class StudentAccess(models.Model):
    """Mini App login of one pupil (D42). It is not a CRM user and opens nothing in the CRM."""
    student = models.OneToOneField(Student, primary_key=True, on_delete=models.PROTECT, related_name='access')
    password = models.CharField(max_length=128)
    # A new key on every password reset ends all earlier sign-ins.
    session_key = models.UUIDField(default=uuid.uuid4)
    # Siblings may share one phone, so this is not unique.
    telegram_id = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class RewardOrder(models.Model):
    """A reward ordered in the Mini App. Cancelled means that its coin entry has a reversal."""
    redemption = models.OneToOneField(Redemption, primary_key=True, on_delete=models.PROTECT, related_name='order')
    key = models.UUIDField(unique=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    delivered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='+')

    class Meta:
        constraints = [models.CheckConstraint(name='order_delivery_complete',
            condition=Q(delivered_at__isnull=True, delivered_by__isnull=True)
                | Q(delivered_at__isnull=False, delivered_by__isnull=False))]


class RewardPhoto(models.Model):
    # Kept in the DB like staff photos: no media volume to back up or serve separately.
    reward = models.OneToOneField(Reward, primary_key=True, on_delete=models.CASCADE, related_name='photo')
    image = models.BinaryField()
    updated_at = models.DateTimeField(auto_now=True)
