"""Put the owner's gift list into the shop. Running it again changes nothing that is already there."""
import uuid

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import User
from gamification.gifts import GIFTS
from gamification.models import Reward
from gamification.services import save_catalog
from portal.starter import GIFT_REASON, add_gifts


class Command(BaseCommand):
    help = __doc__

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True, help='Administrator or owner who answers for the change')
        parser.add_argument('--stock', type=int, default=0, help='How many of each new gift the centre has now')
        parser.add_argument('--hide-others', action='store_true', help='Take every other gift out of the shop')

    @transaction.atomic
    def handle(self, *, username, stock, hide_others, **options):
        actor = User.objects.filter(username=username, is_active=True, role__in=['ADMIN', 'SUPERADMIN']).first()
        if actor is None or stock < 0:
            raise CommandError('An active administrator and a stock of zero or more are needed.')
        added = add_gifts(actor, stock)
        hidden = 0
        if hide_others:
            for row in Reward.objects.filter(is_active=True).exclude(name__in=[gift[1] for gift in GIFTS]):
                save_catalog(actor=actor, model=Reward, pk=row.pk, expected_version=row.version, key=uuid.uuid4(), reason=GIFT_REASON,
                    data={'is_active': False})
                hidden += 1
        self.stdout.write(f'Added {added}, hidden {hidden}.')
