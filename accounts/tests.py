from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.hashers import make_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.db import close_old_connections
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import services
from .models import SecurityEvent, User
from .policies import require_assignment

PASSWORD = 'Suniy-test-Paroli!2026'


@override_settings(SECURE_SSL_REDIRECT=False)
class AccountsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for name, role in [('owner', 'SUPERADMIN'), ('admin', 'ADMIN'), ('teacher', 'TEACHER'), ('other', 'TEACHER')]:
            setattr(cls, name, User.objects.create_user(
                username=name, password=PASSWORD, role=role, must_change_password=False,
            ))

    def sign_in(self, user, client=None):
        client = client or self.client
        response = client.post(reverse('login'), {'username': user.username, 'password': PASSWORD})
        self.assertEqual(response.status_code, 302)
        return client

    @staticmethod
    def image_file(size=(400, 300), fmt='PNG', name='me.png'):
        from io import BytesIO

        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        buf = BytesIO()
        Image.new('RGB', size, (200, 40, 50)).save(buf, fmt)
        return SimpleUploadedFile(name, buf.getvalue(), content_type='image/png')

    def test_owner_menu_oversees_and_admin_menu_runs_the_day(self):
        # D40 (2026-12-21): owner sees numbers, money, people and history; daily work is the admin's menu.
        def labels(user):
            client = self.sign_in(user, self.client_class())
            nav = client.get(reverse('dashboard')).context['workspace']['navigation']
            return client, [link['label'] for section in nav for link in section['items']]

        owner, owner_labels = labels(self.owner)
        self.assertEqual(owner_labels, ['Bosh sahifa', 'Hisobot va maosh', 'Qarzdorlar', 'Guruhlar', 'O‘quvchilar',
                                        'O‘qituvchilar', 'Xodimlar', 'Amallar tarixi'])
        _, admin_labels = labels(self.admin)
        # Owner 2026-12-21: the admin menu is daily work only; setup pages sit on Sozlamalar.
        self.assertEqual(admin_labels, ['Bosh sahifa', 'Darslar va davomat', 'Guruhlar', 'O‘quvchilar', 'Qiziqqanlar', 'Buyurtmalar', 'Fikrlar', 'To‘lovlar',
                                        'Qarzdorlar', 'O‘qituvchilar', 'Sozlamalar'])
        admin = self.sign_in(self.admin, self.client_class())
        hub = admin.get(reverse('settings-hub'))
        for url in (reverse('academics:list', args=['courses']), reverse('academics:list', args=['rooms']),
                    reverse('coins:index'), reverse('reports:index'), reverse('academics:audit')):
            self.assertContains(hub, url)
        self.assertNotContains(hub, reverse('staff-list'))
        rooms_nav = admin.get(reverse('academics:list', args=['rooms'])).context['workspace']['navigation']
        self.assertEqual([link['label'] for section in rooms_nav for link in section['items'] if link['active']], ['Sozlamalar'])
        self.assertEqual(self.sign_in(self.teacher, self.client_class()).get(reverse('settings-hub')).status_code, 403)
        # Owner keeps the spec's server rights: daily pages still open by direct link, without create buttons.
        self.assertEqual(owner.get(reverse('billing:index')).status_code, 200)
        groups = owner.get(reverse('academics:list', args=['groups']))
        self.assertNotContains(groups, reverse('academics:create', args=['groups']))

    def test_admin_profile_breadcrumb_and_account_note(self):
        admin = self.sign_in(self.admin, self.client_class())
        self.assertEqual(admin.get(reverse('profile')).context['workspace']['current'], 'Mening profilim')
        edit = admin.get(reverse('profile-edit'))
        self.assertEqual(edit.context['workspace']['current'], 'Profilni tahrirlash')
        self.assertContains(edit, 'Login va rolni markaz egasi o‘zgartiradi.')
        self.assertNotContains(edit, 'guruh biriktirishini administrator')

    def test_liquid_glass_only_for_management(self):
        # Owner choice 2026-12-21: owner/admin panels use liquid glass; the teacher panel stays flat.
        for user, expected in [(self.owner, True), (self.admin, True), (self.teacher, False)]:
            page = self.sign_in(user, self.client_class()).get(reverse('dashboard'))
            self.assertEqual('data-style="glass"' in page.content.decode(), expected, user.username)

    def test_only_the_most_specific_menu_item_is_active(self):
        client = self.sign_in(self.admin)
        nav = client.get(reverse('billing:debtors')).context['workspace']['navigation']
        active = [link['label'] for section in nav for link in section['items'] if link['active']]
        self.assertEqual(active, ['Qarzdorlar'])

    def test_teacher_edits_own_name_and_phone(self):
        self.sign_in(self.teacher)
        page = self.client.get(reverse('profile'))
        self.assertContains(page, reverse('profile-edit'))
        response = self.client.post(reverse('profile-edit'), {
            'first_name': 'Jasur', 'last_name': 'Karimov', 'phone': '90 312 99 98'})
        self.assertRedirects(response, reverse('profile'), fetch_redirect_response=False)
        self.teacher.refresh_from_db()
        self.assertEqual((self.teacher.first_name, self.teacher.last_name, self.teacher.phone),
                         ('Jasur', 'Karimov', '+998 90 312 99 98'))
        self.assertContains(self.client.get(reverse('profile')), '+998 90 312 99 98')
        self.assertTrue(SecurityEvent.objects.filter(target=self.teacher, action='profile.updated').exists())
        bad = self.client.post(reverse('profile-edit'), {'first_name': 'Jasur', 'phone': '12345'})
        self.assertContains(bad, '+998 90 123 45 67 ko‘rinishida', status_code=200)

    def test_profile_photo_is_square_jpeg_and_shown_in_top_bar(self):
        from io import BytesIO

        from PIL import Image
        from .models import ProfilePhoto
        self.sign_in(self.teacher)
        self.client.post(reverse('profile-edit'), {'first_name': 'T', 'photo': self.image_file()})
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.photo_version, 1)
        with Image.open(BytesIO(bytes(ProfilePhoto.objects.get(user=self.teacher).image))) as img:
            self.assertEqual((img.format, img.size), ('JPEG', (256, 256)))
        url = reverse('profile-photo', args=[self.teacher.pk])
        self.assertContains(self.client.get(reverse('profile')), f'{url}?v=1')
        served = self.client.get(url)
        self.assertEqual((served.status_code, served['Content-Type']), (200, 'image/jpeg'))
        self.client.post(reverse('profile-edit'), {'first_name': 'T', 'remove_photo': 'on'})
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.photo_version, 0)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(Client().get(url).status_code, 302)

    def test_photo_code_stays_clear_of_imagemath(self):
        # D44: CI ignores CVE-2026-137940 only because crafted TIFFs and ImageMath are out of reach.
        import sys
        from io import BytesIO

        from PIL import Image
        for fmt in ('JPEG', 'PNG', 'WEBP'):
            self.assertTrue(services.square_photo(self.image_file(fmt=fmt)))
        self.assertNotIn('PIL.ImageMath', sys.modules)
        tiff = BytesIO()
        Image.new('I', (1, 1), -2147483648).save(tiff, 'TIFF')
        tiff.seek(0)
        with self.assertRaises(ValidationError):
            services.square_photo(tiff)

    def test_profile_photo_rejects_non_images(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.sign_in(self.teacher)
        fake = SimpleUploadedFile('x.png', b'<svg onload=alert(1)>', content_type='image/png')
        response = self.client.post(reverse('profile-edit'), {'first_name': 'T', 'photo': fake})
        self.assertEqual(response.status_code, 200)
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.photo_version, 0)

    def test_password_form_speaks_uzbek(self):
        self.sign_in(self.teacher)
        page = self.client.get(reverse('password-change'))
        self.assertContains(page, 'Hozirgi parol')
        self.assertNotContains(page, 'Old password')
        self.assertNotContains(page, 'Your password')

    def test_top_bar_season_follows_tashkent_month(self):
        from datetime import date
        from .context_processors import SEASON_BY_MONTH
        self.assertEqual(sorted(SEASON_BY_MONTH), list(range(1, 13)))
        self.sign_in(self.teacher)
        for day, season in [(date(2026, 12, 19), 'winter'), (date(2026, 4, 1), 'spring'),
                            (date(2026, 7, 1), 'summer'), (date(2026, 10, 1), 'autumn')]:
            with patch('accounts.context_processors.timezone.localdate', return_value=day):
                page = self.client.get(reverse('profile'))
            self.assertContains(page, f'season-fx season-{season}" aria-hidden="true"')
        # Day/night switch sits in the same top bar; the choice itself lives in the browser.
        self.assertContains(page, 'data-theme-set="dark"')
        self.assertContains(page, 'theme.js')

    def test_login_logout_and_no_store(self):
        self.sign_in(self.teacher)
        page = self.client.get('/')
        self.assertEqual(page.status_code, 200)
        self.assertIn('no-store', page.headers['Cache-Control'])
        self.assertNotContains(page, 'Xodimlar')
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        self.assertEqual(self.client.post('/logout/').status_code, 302)
        self.assertEqual(self.client.get('/').status_code, 302)

    def test_teacher_direct_management_access_denied(self):
        self.sign_in(self.teacher)
        for path in ['/staff/', '/staff/create/', f'/staff/{self.other.pk}/state/', f'/staff/{self.other.pk}/reset/']:
            self.assertEqual(self.client.get(path).status_code, 403)
            self.assertEqual(self.client.post(path, {}).status_code, 403)

    def test_admin_cannot_create_admin_or_owner_even_with_forged_payload(self):
        self.sign_in(self.admin)
        for role in ['ADMIN', 'SUPERADMIN']:
            response = self.client.post('/staff/create/', {
                'username': 'forged', 'first_name': 'Suniy', 'role': role, 'password': PASSWORD,
                'is_superuser': 'true', 'is_staff': 'true',
            })
            self.assertEqual(response.status_code, 200)
            self.assertFalse(User.objects.filter(username='forged').exists())
            with self.assertRaises(PermissionDenied):
                services.create_staff(actor=self.admin, username='forged', first_name='', role=role, password=PASSWORD)

    def test_owner_creates_admin_and_admin_creates_teacher(self):
        new_admin = services.create_staff(actor=self.owner, username='newadmin', first_name='Admin', role='ADMIN', password=PASSWORD)
        teacher = services.create_staff(actor=new_admin, username='newteacher', first_name='Teacher', role='TEACHER', password=PASSWORD)
        self.assertTrue(teacher.must_change_password)
        self.assertFalse(teacher.is_staff)
        self.assertFalse(teacher.is_superuser)
        self.assertTrue(teacher.check_password(PASSWORD))
        self.assertNotEqual(teacher.password, PASSWORD)
        self.assertEqual(SecurityEvent.objects.filter(action='staff.created').count(), 2)

    def test_eight_character_passwords_create_reset_and_change(self):
        from django.contrib.auth.forms import PasswordChangeForm
        for length in [7, 8]:
            data = dict(actor=self.admin, username=f'boundary-{length}', first_name='Sinov',
                        role='TEACHER', password='V7!kQ2@x'[:length])
            if length == 7:
                with self.assertRaises(ValidationError):
                    services.create_staff(**data)
            else:
                user = services.create_staff(**data)
        self.assertTrue(user.check_password('V7!kQ2@x'))
        with self.assertRaises(ValidationError):
            services.reset_password(actor=self.admin, target_id=user.pk, password='R4$mZ8!')
        services.reset_password(actor=self.admin, target_id=user.pk, password='R4$mZ8!p')
        user.refresh_from_db()
        form = PasswordChangeForm(user, {'old_password': 'R4$mZ8!p',
            'new_password1': 'T6@hN3$z', 'new_password2': 'T6@hN3$z'})
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.assertTrue(user.check_password('T6@hN3$z'))

    def test_admin_does_not_see_or_mutate_owner(self):
        self.sign_in(self.admin)
        self.assertNotContains(self.client.get('/staff/'), 'owner')
        self.assertEqual(self.client.post(f'/staff/{self.owner.pk}/state/', {'active': '0', 'reason': 'test'}).status_code, 404)

    def test_disable_and_reenable_invalidates_existing_sessions(self):
        self.sign_in(self.teacher)
        services.change_account_state(actor=self.admin, target_id=self.teacher.pk, active=False, reason='Test block')
        services.change_account_state(actor=self.admin, target_id=self.teacher.pk, active=True, reason='Test unblock')
        self.assertEqual(self.client.get('/').status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_blocked_account_cannot_login(self):
        services.change_account_state(actor=self.admin, target_id=self.teacher.pk, active=False, reason='Test')
        self.client.post('/login/', {'username': 'teacher', 'password': PASSWORD})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_last_owner_protected(self):
        with self.assertRaises(ValidationError):
            services.change_account_state(actor=self.owner, target_id=self.owner.pk, active=False, reason='Test')
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.is_active)

    def test_stale_actor_rechecked_inside_transaction(self):
        User.objects.filter(pk=self.admin.pk).update(is_active=False)
        with self.assertRaises(PermissionDenied):
            services.create_staff(actor=self.admin, username='nope', first_name='', role='TEACHER', password=PASSWORD)

    def test_first_password_change_required_and_revokes_other_session(self):
        User.objects.filter(pk=self.teacher.pk).update(must_change_password=True)
        self.teacher.refresh_from_db()
        other_client = Client()
        self.sign_in(self.teacher, other_client)
        self.sign_in(self.teacher)
        self.assertRedirects(self.client.get('/'), '/password/', fetch_redirect_response=False)
        self.assertRedirects(self.client.get('/staff/'), '/password/', fetch_redirect_response=False)
        response = self.client.post('/password/', {
            'old_password': PASSWORD, 'new_password1': 'Changed-Test!Random-271',
            'new_password2': 'Changed-Test!Random-271',
        })
        self.assertRedirects(response, '/', fetch_redirect_response=False)
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(other_client.get('/').status_code, 302)

    def test_password_reset_revokes_session_and_requires_change(self):
        self.sign_in(self.teacher)
        services.reset_password(actor=self.admin, target_id=self.teacher.pk, password='Reset-Suniy-2026!')
        self.assertEqual(self.client.get('/').status_code, 302)
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.must_change_password)

    def test_scope_does_not_disclose_foreign_object(self):
        require_assignment(self.teacher, self.teacher.pk)
        require_assignment(self.admin, self.other.pk)
        with self.assertRaises(Http404):
            require_assignment(self.teacher, self.other.pk)

    def test_login_throttle_and_expiry(self):
        for _ in range(5):
            self.client.post('/login/', {'username': 'teacher', 'password': 'wrong'})
        self.assertEqual(self.client.post('/login/', {'username': 'teacher', 'password': PASSWORD}).status_code, 429)
        later = timezone.now() + timedelta(minutes=16)
        with patch('accounts.services.timezone.now', return_value=later):
            self.assertEqual(self.client.post('/login/', {'username': 'teacher', 'password': PASSWORD}).status_code, 302)

    def _login(self, username, password, ip):
        return self.client.post('/login/', {'username': username, 'password': password}, REMOTE_ADDR=ip)

    def test_one_users_mistakes_do_not_lock_out_shared_ip(self):
        for _ in range(5):
            self._login('teacher', 'wrong', '10.0.0.7')
        self.assertEqual(self._login('teacher', PASSWORD, '10.0.0.7').status_code, 429)
        self.assertEqual(self._login('owner', PASSWORD, '10.0.0.7').status_code, 302)

    def test_account_attacked_from_elsewhere_still_opens_for_owner(self):
        for i in range(5):
            self._login('owner', 'wrong', f'203.0.113.{i}')
        self.assertEqual(self._login('owner', PASSWORD, '10.0.0.9').status_code, 302)

    def test_distributed_guessing_blocks_account(self):
        for i in range(services.THROTTLE_LIMITS['account']):
            self._login('teacher', 'wrong', f'203.0.113.{i}')
        self.assertEqual(self._login('teacher', PASSWORD, '10.0.0.9').status_code, 429)

    def test_spraying_from_one_ip_is_blocked_and_success_does_not_reset_it(self):
        for i in range(services.THROTTLE_LIMITS['ip'] - 1):
            self._login(f'guess{i}', 'wrong', '198.51.100.4')
            if i % 4 == 3:
                self.assertEqual(self._login('admin', PASSWORD, '198.51.100.4').status_code, 302)
                self.client.logout()
        self._login('guess-last', 'wrong', '198.51.100.4')
        self.assertEqual(self._login('admin', PASSWORD, '198.51.100.4').status_code, 429)

    def test_old_failures_expire_and_stale_counters_are_pruned(self):
        from .models import LoginThrottle
        for _ in range(4):
            self._login('teacher', 'wrong', '10.0.0.7')
        later = timezone.now() + timedelta(minutes=16)
        with patch('accounts.services.timezone.now', return_value=later):
            self._login('teacher', 'wrong', '10.0.0.7')
            self.assertEqual(self._login('teacher', PASSWORD, '10.0.0.7').status_code, 302)
        self.assertGreater(LoginThrottle.objects.count(), 0)
        self.assertGreater(services.prune_login_throttles(now=timezone.now() + timedelta(hours=1)), 0)

    def test_csrf_required_for_login_and_mutations(self):
        client = Client(enforce_csrf_checks=True)
        failed = client.post('/login/', {'username': 'owner', 'password': PASSWORD})
        self.assertEqual(failed.status_code, 403)
        self.assertContains(failed, 'Ma’lumot saqlanmadi', status_code=403)
        self.assertNotContains(failed, 'CSRF cookie not set', status_code=403)
        client.get('/login/')
        token = client.cookies['csrftoken'].value
        response = client.post('/login/', {'username': 'owner', 'password': PASSWORD, 'csrfmiddlewaretoken': token})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(client.post('/staff/create/', {}).status_code, 403)
        self.assertEqual(client.post('/logout/', {}).status_code, 403)

    def test_database_health(self):
        self.assertEqual(self.client.get('/health/ready/').json(), {'status': 'ready'})


class PasswordStorageTests(TestCase):
    def test_an_old_password_still_works_and_moves_to_scrypt(self):
        user = User(username='eski', role='TEACHER', password=make_password('Eski-parol-77', hasher='pbkdf2_sha256'))
        user.save()
        self.assertFalse(user.check_password('boshqa'))
        self.assertTrue(user.check_password('Eski-parol-77'))
        user.refresh_from_db()
        self.assertTrue(user.password.startswith('scrypt$'))
        self.assertLessEqual(len(user.password), User._meta.get_field('password').max_length)
        self.assertTrue(user.check_password('Eski-parol-77'))


@override_settings(SECURE_SSL_REDIRECT=False)
class OwnerConcurrencyTests(TransactionTestCase):
    def test_parallel_disabling_owners_keeps_one_active(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        owners = [User.objects.create_user(username=f'owner{i}', role='SUPERADMIN', password=PASSWORD)
                  for i in range(2)]
        barrier = Barrier(2)

        def disable(owner):
            close_old_connections()
            barrier.wait(timeout=10)
            try:
                services.change_account_state(actor=owner, target_id=owner.pk, active=False, reason='Race test')
                return 'disabled'
            except ValidationError:
                return 'protected'
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(disable, owners))
        self.assertCountEqual(results, ['disabled', 'protected'])
        self.assertEqual(User.objects.filter(role='SUPERADMIN', is_active=True).count(), 1)
