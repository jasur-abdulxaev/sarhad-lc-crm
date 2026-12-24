"""The owner's gift list goes into the shop once, with a photo for every gift (D58)."""
from io import StringIO

from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import TestCase

from portal.models import RewardPhoto

from .gifts import CREDITS, GIFTS
from .models import Reward
from .tests import CoinMixin


class GiftListTests(CoinMixin, TestCase):
    def load(self, *args):
        out = StringIO()
        call_command('load_gifts', f'--username={self.admin.username}', *args, stdout=out)
        return out.getvalue().strip()

    def test_every_gift_has_a_photo_and_a_link(self):
        self.assertEqual((len(GIFTS), len({gift[1] for gift in GIFTS})), (30, 30))
        for slug, _, coins, price, page in GIFTS:
            photo = settings.BASE_DIR / 'static' / 'gifts' / f'{slug}.jpg'
            self.assertEqual(photo.read_bytes()[:3], b'\xff\xd8\xff', slug)
            self.assertLess(photo.stat().st_size, 90_000, slug)
            self.assertTrue(coins > 0 and price > 0 and 'skuId=' in page, slug)
        self.assertTrue(all(author and licence and page.startswith('https://') for _, author, licence, page in CREDITS))

    def test_loading_twice_changes_nothing(self):
        self.fixture()
        self.assertEqual(self.load('--stock=5', '--hide-others'), 'Added 30, hidden 1.')
        self.assertEqual(Reward.objects.filter(is_active=True, stock=5).count(), 30)
        self.assertEqual(RewardPhoto.objects.count(), 30)
        Reward.objects.filter(name=GIFTS[0][1]).update(stock=2)
        self.assertEqual(self.load('--stock=5'), 'Added 0, hidden 0.')
        self.assertEqual(Reward.objects.get(name=GIFTS[0][1]).stock, 2)
        with self.assertRaises(CommandError):
            call_command('load_gifts', f'--username={self.teacher.username}')
