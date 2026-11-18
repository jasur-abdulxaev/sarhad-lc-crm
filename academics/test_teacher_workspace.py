import uuid
from datetime import time, timedelta
from django.test import TestCase, override_settings
from django.urls import reverse
from gamification.models import CoinEntry
from . import lessons
from .models import Room, SessionRoster
from .tests import DataMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class TeacherWorkspaceTests(DataMixin, TestCase):
    def setUp(self):
        self.login_as(self.teacher)
        self.url = reverse('academics:teaching-group', args=[self.group.pk])
        self.room = Room.objects.create(name='Workspace room', capacity=4)

    def create_lesson(self, day=None):
        return lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
            local_date=day or self.today, starts_at=time(10), ends_at=time(11))

    def coin_data(self, student=None):
        return dict(action='coin', student_id=str(student or self.student.pk), amount=5,
            reason='Homework', key=str(uuid.uuid4()))

    def test_coin_inline_without_lesson_and_idempotent(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Bugun faol dars yo‘q')
        self.assertContains(response, '+ Coin berish')
        data = self.coin_data()
        for _ in range(2):
            self.assertEqual(self.client.post(self.url, data).status_code, 302)
        self.assertEqual(CoinEntry.objects.filter(kind='earn').count(), 1)
        self.assertContains(self.client.get(self.url), '5 coin')

    def test_inline_attendance_and_stale_version(self):
        lesson = self.create_lesson()
        response = self.client.get(self.url)
        self.assertContains(response, 'form="attendance-form"')
        data = dict(action='attendance', lesson_id=str(lesson.pk), expected_version=1,
            **{str(self.student.pk): 'present'})
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        self.assertEqual(SessionRoster.objects.get(session=lesson).mark, 'present')
        self.assertEqual(self.client.post(self.url, data).status_code, 409)
        self.assertEqual(CoinEntry.objects.count(), 0)

    def test_scope_dates_and_privacy(self):
        lesson = self.create_lesson(self.today + timedelta(days=1))
        data = dict(action='attendance', lesson_id=str(lesson.pk), expected_version=1,
            **{str(self.student.pk): 'present'})
        self.assertEqual(self.client.post(self.url, data).status_code, 400)
        self.assertEqual(self.client.post(self.url, self.coin_data(self.foreign.pk)).status_code, 400)
        foreign = reverse('academics:teaching-group', args=[self.foreign_group.pk])
        self.assertEqual(self.client.post(foreign, self.coin_data()).status_code, 404)
        body = self.client.get(self.url).content.decode()
        for value in ['PRIVATE-PHONE', 'PRIVATE-NOTES', '681301', '713501', 'FOREIGN-GUARDIAN', 'tel:']:
            self.assertNotIn(value, body)
        self.assertIn('Guardian Test', body)
        self.assertIn('+999000000001', body)
        self.assertEqual(CoinEntry.objects.count(), 0)
        self.login_as(self.admin)
        self.assertEqual(self.client.post(self.url, self.coin_data()).status_code, 403)
