"""The owner's gift list goes into the shop once, with a photo for every gift (D58)."""
from io import StringIO

from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import TestCase

from portal.models import RewardPhoto

from .gifts import GIFTS, PHOTOS, photo, renew_photos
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
            image = photo(slug)
            self.assertEqual(image[:3], b'\xff\xd8\xff', slug)
            self.assertLess(len(image), 90_000, slug)
            self.assertTrue(coins > 0 and price > 0 and 'skuId=' in page, slug)
        self.assertEqual({path.stem for path in PHOTOS.iterdir()}, {gift[0] for gift in GIFTS})

    def test_loading_twice_changes_nothing(self):
        self.fixture()
        self.assertEqual(self.load('--hide-others'), 'Added 30, hidden 1.')
        self.assertEqual(Reward.objects.filter(is_active=True).count(), 30)
        self.assertEqual(RewardPhoto.objects.count(), 30)
        Reward.objects.filter(name=GIFTS[0][1]).update(coin_price=2)
        self.assertEqual(self.load(), 'Added 0, hidden 0.')
        self.assertEqual(Reward.objects.get(name=GIFTS[0][1]).coin_price, 2)
        with self.assertRaises(CommandError):
            call_command('load_gifts', f'--username={self.teacher.username}')

    def test_a_filled_shop_gets_the_new_photos_once(self):
        self.load()
        old = (settings.BASE_DIR / 'static' / 'gifts' / 'daftar.jpg').read_bytes()  # one of the first photos, still a ready photo
        first, second = (RewardPhoto.objects.get(reward__name=gift[1]) for gift in GIFTS[:2])
        for row, image in ((first, old), (second, b'uploaded by management')):
            row.image = image
            row.save()
        seen = RewardPhoto.objects.get(pk=first.pk).updated_at
        self.assertEqual((renew_photos(RewardPhoto), renew_photos(RewardPhoto)), (1, 0))
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual((bytes(first.image), bytes(second.image)), (photo(GIFTS[0][0]), b'uploaded by management'))
        self.assertGreater(first.updated_at, seen)  # phones keep a photo for a year under its time
