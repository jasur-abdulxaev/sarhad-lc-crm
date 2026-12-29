"""An empty database becomes a working app with one button (D92)."""
from django.test import TestCase
from django.urls import reverse

from academics.models import AuditEvent, Course
from academics.tests import DataMixin
from gamification.models import Reward

from . import games, play
from .models import Question, RewardPhoto


class StarterTests(DataMixin, TestCase):
    def setUp(self):
        self.url = reverse('portal:starter')

    def test_one_button_makes_every_game_playable(self):
        self.login_as(self.admin)
        self.assertContains(self.client.get('/'), 'Ilovani to‘ldirish')
        Course.objects.create(name='Tarix', monthly_price=300000)
        self.assertRedirects(self.client.post(self.url), '/')
        self.assertNotContains(self.client.get('/'), 'Ilovani to‘ldirish')
        self.assertEqual((Course.objects.count(), Reward.objects.count(), RewardPhoto.objects.count()), (6, 30, 30))  # and the test course
        self.assertEqual(Course.objects.get(name='Tarix').monthly_price, 300000)
        self.assertFalse(Question.objects.exclude(status='approved', approved_by=self.admin).exists())
        self.assertEqual(AuditEvent.objects.filter(action='questions.loaded').count(), 5)
        self.assertEqual(play.subjects().count(), 5)
        for kind in games.NAMES:
            self.assertTrue(games.subjects(kind), kind)
        count = Question.objects.count()
        self.client.post(self.url)
        self.assertEqual((Question.objects.count(), Reward.objects.count()), (count, 30))

    def test_guest_sees_gifts_without_sold_out(self):
        self.login_as(self.admin)
        self.client.post(self.url)
        self.client.logout()
        page = self.client.get(reverse('portal:shop'))
        self.assertContains(page, 'Rubik kubigi')
        self.assertNotContains(page, 'Tugagan')
        self.assertNotContains(page, 'mualliflari')

    def test_only_management_may_fill(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.login_as(self.admin)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertFalse(Question.objects.exists())
