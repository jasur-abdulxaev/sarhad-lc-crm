import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from academics.models import Group, Record, Student


class CoinCategory(Record):
    name = models.CharField('Sabab nomi', max_length=100, unique=True)
    suggested_amount = models.PositiveIntegerField('Tavsiya coin', default=1)
    is_active = models.BooleanField('Faol', default=True)

    class Meta:
        ordering = ['name']
        constraints = [models.CheckConstraint(condition=Q(suggested_amount__gt=0), name='category_positive')]

    def __str__(self):
        return self.name


class CoinWallet(models.Model):
    student = models.OneToOneField(Student, primary_key=True, on_delete=models.PROTECT)
    balance = models.BigIntegerField(default=0)


class Reward(Record):
    name = models.CharField('Sovg‘a nomi', max_length=120, unique=True)
    coin_price = models.PositiveIntegerField('Coin narxi')
    stock = models.PositiveIntegerField('Qoldiq', default=0)  # not used since D93: gifts are bought after the order
    is_active = models.BooleanField('Faol', default=True)

    class Meta:
        ordering = ['name']
        constraints = [models.CheckConstraint(condition=Q(coin_price__gt=0), name='reward_price_positive')]

    def __str__(self):
        return self.name


class CoinEntry(models.Model):
    class Kind(models.TextChoices):
        EARN = 'earn', 'Berilgan'
        DEDUCTION = 'deduction', 'Ayirilgan'
        REDEEM = 'redeem', 'Sovg‘aga sarflangan'
        REVERSAL = 'reversal', 'Qaytarish'
        ADJUSTMENT = 'admin_adjustment', 'Boshqaruv tuzatishi'
        EXPIRED = 'expired', 'Muddati tugagan'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    wallet = models.ForeignKey(CoinWallet, on_delete=models.PROTECT, related_name='entries')
    amount = models.BigIntegerField()
    kind = models.CharField(max_length=20, choices=Kind.choices)
    group = models.ForeignKey(Group, on_delete=models.PROTECT, null=True, blank=True)
    category = models.ForeignKey(CoinCategory, on_delete=models.PROTECT, null=True, blank=True)
    category_name = models.CharField(max_length=100, blank=True)
    reason = models.CharField(max_length=300)
    # Empty when the pupil ordered a reward or the system expired frozen coins (D42).
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    reversal_of = models.OneToOneField('self', on_delete=models.PROTECT, null=True, blank=True, related_name='reversal')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']
        indexes = [models.Index(fields=['group', 'created_at']), models.Index(fields=['actor', 'created_at'])]
        constraints = [
            models.CheckConstraint(condition=~Q(amount=0), name='coin_amount_nonzero'),
            models.CheckConstraint(condition=(Q(kind='earn', amount__gt=0, group__isnull=False, reversal_of__isnull=True)
                | Q(kind='deduction', amount__lt=0, group__isnull=False, reversal_of__isnull=True)
                | Q(kind='redeem', amount__lt=0, reversal_of__isnull=True)
                | Q(kind='reversal', reversal_of__isnull=False)
                | Q(kind='admin_adjustment', reversal_of__isnull=True)
                | Q(kind='expired', amount__lt=0, reversal_of__isnull=True)), name='coin_entry_valid_kind'),
            models.CheckConstraint(condition=Q(actor__isnull=False) | Q(kind__in=['redeem', 'expired']),
                name='coin_entry_actor_required'),
            models.CheckConstraint(condition=~Q(id=F('reversal_of')), name='coin_no_self_reversal'),
        ]


class Redemption(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reward = models.ForeignKey(Reward, on_delete=models.PROTECT)
    entry = models.OneToOneField(CoinEntry, on_delete=models.PROTECT, related_name='redemption')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.PositiveIntegerField()
    reward_name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(quantity__gt=0, unit_price__gt=0), name='redemption_positive')]


class CoinRequest(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    operation = models.CharField(max_length=32)
    key = models.UUIDField()
    payload_hash = models.CharField(max_length=64)
    result_id = models.UUIDField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['actor', 'operation', 'key'], name='coin_unique_request')]
