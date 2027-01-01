from datetime import timedelta

import pyotp

from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from .models import SecurityEvent, User


@override_settings(SECURE_SSL_REDIRECT=False, OWNER_MFA_REQUIRED=True)
class OwnerMfaTests(TestCase):
    def setUp(self):
        self.password = 'local-password-for-owner-fixture-102'
        self.owner = User.objects.create_user(username='mfa-owner', role='SUPERADMIN',
            password=self.password, must_change_password=False)
        self.seed = pyotp.random_base32()
        self.login_data = {'username': self.owner.username, 'password': self.password}

    def test_factor_required_replay_rejected_and_recovery_revokes_session(self):
        self.assertEqual(self.client.post('/login/', self.login_data).status_code, 200)
        code = pyotp.TOTP(self.seed).now()
        with self.settings(OWNER_MFA_KEYS={str(self.owner.pk): self.seed}):
            self.assertEqual(self.client.post('/login/', {**self.login_data, 'mfa_code': code}).status_code, 302)
            self.assertEqual(self.client.get('/').status_code, 200)
            self.assertEqual(Client().post('/login/', {**self.login_data, 'mfa_code': code}).status_code, 200)
        new_seed = pyotp.random_base32()
        with self.settings(OWNER_MFA_KEYS={str(self.owner.pk): new_seed}):
            call_command('revoke_owner_sessions', self.owner.username, verbosity=0)
            self.assertTrue(SecurityEvent.objects.filter(target=self.owner, action='owner.sessions_revoked').exists())
            self.assertEqual(self.client.get('/').status_code, 302)
            new_code = pyotp.TOTP(new_seed).at(timezone.now() + timedelta(seconds=30))
            self.assertEqual(self.client.post('/login/', {**self.login_data, 'mfa_code': new_code}).status_code, 302)

    def test_password_alone_is_enough_when_the_owner_turned_the_code_off(self):
        with self.settings(OWNER_MFA_REQUIRED=False, OWNER_MFA_KEYS={str(self.owner.pk): self.seed}):
            self.assertNotContains(self.client.get('/login/'), 'mfa_code')
            self.assertEqual(Client().post('/login/', {**self.login_data, 'password': 'wrong'}).status_code, 200)
            self.assertEqual(self.client.post('/login/', self.login_data).status_code, 302)
            self.assertEqual(self.client.get('/').status_code, 200)

    def test_password_only_sessions_do_not_survive_mfa_enforcement(self):
        with self.settings(OWNER_MFA_REQUIRED=False):
            self.assertEqual(self.client.post('/login/', self.login_data).status_code, 302)
        self.assertEqual(self.client.get('/').status_code, 302)
