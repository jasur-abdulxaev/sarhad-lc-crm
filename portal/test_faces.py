"""The profile photo taken from Telegram (D67). Telegram itself is always replaced here."""
import json
from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from accounts.models import ProfilePhoto, User

from . import telegram
from .models import PupilPhoto
from .tests import TOKEN, PortalMixin, init_data

PASSWORD = 'Sinov-parol-2026'


def picture(fmt='PNG'):
    out = BytesIO()
    Image.new('RGB', (320, 240), (200, 40, 50)).save(out, fmt)
    return out.getvalue()


def answers(mark='photo-1', data=None):
    """What Telegram says, in order: the list of photos, the file's place, the file."""
    size = {'width': 320, 'file_id': 'big/1', 'file_unique_id': mark}
    small = {'width': 160, 'file_id': 'small', 'file_unique_id': mark + 's'}
    return [json.dumps({'result': {'photos': [[size, small]]}}).encode(), json.dumps({'result': {'file_path': 'photos/a.jpg'}}).encode(),
        picture('JPEG') if data is None else data]


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN)
class FaceTests(PortalMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.teacher.set_password(PASSWORD)
        self.teacher.save()

    def enter(self):
        self.client.post(reverse('portal:login') + '?who=teacher', {'code': 'teacher', 'password': PASSWORD})

    def open_app(self, replies, signed=None):
        """One start of the app inside Telegram: (address of the photo, number of requests to Telegram)."""
        with patch('portal.telegram._read', side_effect=replies) as read:
            response = self.client.post(reverse('portal:face-telegram'), {'init_data': init_data() if signed is None else signed})
        self.assertEqual(response.status_code, 200)
        return response.json()['url'], read.call_count

    def test_pupil_gets_the_photo_once_and_sees_only_their_own(self):
        self.sign_in()
        self.assertContains(self.client.get(reverse('portal:profile')), 'data-telegram-photo')
        address, asked = self.open_app(answers())
        self.assertEqual((address, asked), (reverse('portal:face') + '?v=photo-1', 3))
        self.assertContains(self.client.get(reverse('portal:profile')), f'<img class="face" src="{address}"')
        served = self.client.get(address)
        with Image.open(BytesIO(served.content)) as image:
            self.assertEqual((image.format, image.size), ('JPEG', (256, 256)))
        self.assertIn('private', served['Cache-Control'])
        self.assertEqual(self.open_app(answers()), (address, 1))  # the same photo is not downloaded again
        self.assertEqual(self.open_app(answers('photo-2')), (reverse('portal:face') + '?v=photo-2', 3))
        self.assertEqual(PupilPhoto.objects.count(), 1)
        self.assertEqual(self.client_class().get(address).status_code, 404)

    def test_no_photo_keeps_the_letter_and_a_silent_telegram_keeps_the_old_photo(self):
        self.sign_in()
        for replies in ([json.dumps({'result': {'photos': []}}).encode()], OSError('no internet'), answers(data=b'<svg></svg>')):
            self.assertEqual(self.open_app(replies)[0], '')
        self.assertContains(self.client.get(reverse('portal:profile')), '<i class="face"')
        address, _ = self.open_app(answers())
        self.assertEqual(self.open_app(OSError('no internet'))[0], address)

    def test_only_signed_data_of_a_signed_in_person_counts(self):
        def post(client, data):
            return client.post(reverse('portal:face-telegram'), {'init_data': data}).status_code
        with patch('portal.telegram._read') as read:
            self.assertEqual(post(self.client, init_data()), 403)
            self.sign_in()
            for data in ('', 'user=1', init_data(token='2:x'), init_data(age=25 * 60 * 60)):
                self.assertEqual(post(self.client, data), 403)
        read.assert_not_called()
        self.assertEqual(self.client.get(reverse('portal:face-telegram')).status_code, 405)

    def test_teacher_photo_is_the_same_on_the_website(self):
        self.enter()
        address, _ = self.open_app(answers())
        self.assertEqual(address, reverse('profile-photo', args=[self.teacher.pk]) + '?v=1')
        for page in ('portal:teach-profile', 'profile'):
            self.assertContains(self.client.get(reverse(page)), address)
        self.assertEqual(self.open_app(answers('photo-2'))[0], address[:-1] + '2')
        # Removed on the website: the same photo does not come back by itself, a new one does.
        self.client.post(reverse('profile-edit'), {'first_name': 'T', 'remove_photo': 'on'})
        self.assertEqual(self.open_app(answers('photo-2')), ('', 1))
        self.assertNotEqual(self.open_app(answers('photo-3'))[0], '')

    def test_photo_uploaded_by_hand_is_never_replaced(self):
        self.enter()
        self.open_app(answers())
        self.client.post(reverse('profile-edit'), {'first_name': 'T', 'photo': SimpleUploadedFile('me.png', picture(), 'image/png')})
        own = bytes(ProfilePhoto.objects.get(user=self.teacher).image)
        address, asked = self.open_app(answers('photo-2'))
        self.assertEqual((address[-4:], asked), ('?v=2', 0))
        self.assertEqual(bytes(ProfilePhoto.objects.get(user=self.teacher).image), own)
        self.assertIsNone(User.objects.get(pk=self.teacher.pk).telegram_photo)

    def test_requests_name_the_person_and_never_log_the_token(self):
        with patch('portal.telegram._read', side_effect=answers()) as read:
            self.assertEqual(telegram.profile_photo(77)[0], 'photo-1')
        self.assertEqual([call.args[0].replace(TOKEN, 'T') for call in read.call_args_list],
            ['botT/getUserProfilePhotos?user_id=77&limit=1', 'botT/getFile?file_id=big/1', 'file/botT/photos/a.jpg'])
        with patch('portal.telegram.urlopen', side_effect=OSError(TOKEN)), self.assertLogs('portal.telegram') as logs:
            self.assertIsNone(telegram.profile_photo(77))
        self.assertNotIn(TOKEN, ''.join(logs.output))
