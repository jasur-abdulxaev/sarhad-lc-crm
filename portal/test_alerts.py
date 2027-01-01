"""The bot tells management about new orders (D94)."""
import json
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from . import alerts, telegram
from .models import StaffChat
from .tests import PortalMixin

TOKEN = '1:test'


@override_settings(SECURE_SSL_REDIRECT=False, TELEGRAM_BOT_TOKEN=TOKEN, CSRF_TRUSTED_ORIGINS=['https://sarhad.example'])
class StaffAlertTests(PortalMixin, TestCase):
    def link(self, user):
        self.login_as(user)
        with patch('portal.alerts._bot_name', return_value='sinov_bot'):
            address = self.client.get(reverse('portal:alerts-link'))['Location']
        self.assertTrue(address.startswith('https://t.me/sinov_bot?start='))
        start = address.split('start=')[1]
        self.assertLessEqual(len(start), 64)  # Telegram's limit
        return f'/start {start}'

    def say(self, text, chat=55):
        body = {'message': {'chat': {'id': chat, 'type': 'private'}, 'from': {'id': chat}, 'text': text}}
        return self.client.post(reverse('telegram-webhook'), json.dumps(body), content_type='application/json',
            headers={'X-Telegram-Bot-Api-Secret-Token': telegram.webhook_secret()}).json()['text']

    def order_messages(self):
        with patch('portal.telegram.send') as send, self.captureOnCommitCallbacks(execute=True):
            self.order()
        return [(call.args[0], call.args[1], call.kwargs) for call in send.call_args_list if 'Yangi buyurtma' in call.args[1]]

    def test_linked_administrator_and_owner_hear_about_an_order(self):
        for user, chat in ((self.admin, 55), (self.owner, 66)):
            self.assertIn('Ulandi', self.say(self.link(user), chat))
        self.assertContains(self.client.get(reverse('profile')), 'Uzish')
        found = self.order_messages()
        self.assertEqual({chat for chat, *_ in found}, {55, 66})
        self.assertIn(f'{self.student.full_name}: {self.reward.name}, 80 coin', found[0][1])
        self.assertEqual(found[0][2]['reply_markup']['inline_keyboard'][0][0]['url'], 'https://sarhad.example/coins/redemptions/')

    def test_a_link_works_once_and_not_for_long(self):
        text = self.link(self.admin)
        self.assertIn('eskirgan', self.say(text[:-1] + ('0' if text[-1] != '0' else '1')))
        with patch('portal.alerts.time.time', return_value=alerts.time.time() + 11 * 60):
            self.assertIn('eskirgan', self.say(text))
        self.assertIn('Ulandi', self.say(text))
        self.assertIn('eskirgan', self.say(text, 99))
        self.assertEqual(StaffChat.objects.get().telegram_id, 55)

    def test_closed_or_unlinked_account_gets_nothing(self):
        self.say(self.link(self.admin))
        self.say(self.link(self.owner), 66)
        self.client.post(reverse('portal:alerts-unlink'))
        self.admin.is_active = False
        self.admin.save()
        self.assertEqual(self.order_messages(), [])

    def test_trial_message_goes_only_to_the_own_chat(self):
        self.say(self.link(self.owner), 66)
        self.say(self.link(self.admin))
        self.assertEqual(alerts.manager_chats(), {55, 66})
        with patch('portal.telegram.send') as send:
            self.assertContains(self.client.post(reverse('portal:alerts-trial'), follow=True), 'Yuborildi')
        self.assertEqual([call.args[0] for call in send.call_args_list], [55])
        self.client.post(reverse('portal:alerts-unlink'))
        with patch('portal.telegram.send') as send:
            self.assertContains(self.client.post(reverse('portal:alerts-trial'), follow=True), 'Avval Telegramga ulang')
        send.assert_not_called()

    def test_teacher_cannot_link(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(reverse('portal:alerts-link')).status_code, 403)
        self.assertEqual(self.client.post(reverse('portal:alerts-trial')).status_code, 403)
        self.assertNotContains(self.client.get(reverse('profile')), 'Telegramga ulash')

    def test_silent_telegram_is_said_plainly(self):
        self.login_as(self.admin)
        with patch('portal.telegram._read', side_effect=OSError), patch('portal.alerts._name', ''):
            self.assertContains(self.client.get(reverse('portal:alerts-link'), follow=True), 'Telegram javob bermadi')
