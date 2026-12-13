from concurrent.futures import ThreadPoolExecutor
from datetime import time, timedelta
from threading import Barrier

from django.db import close_old_connections
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from . import lessons
from .models import AuditEvent, LessonExam, Room, StudyMaterial
from .tests import DataMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class LearningTests(DataMixin, TestCase):
    def setUp(self):
        room = Room.objects.create(name='Learning room', capacity=8)
        self.lesson = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room.pk,
            local_date=self.today, starts_at=time(10), ends_at=time(11))
        self.future = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room.pk,
            local_date=self.today + timedelta(days=1), starts_at=time(10), ends_at=time(11))
        self.roster = self.lesson.roster.get(student=self.student)
        self.login_as(self.teacher)

    def url(self, section, *, group=None, lesson=None):
        url = reverse('academics:group-learning', args=[(group or self.group).pk, section])
        return url + (f'?lesson={lesson.pk}' if lesson else '')

    def test_legacy_topic_is_hidden_and_grade_and_exam_stay_separate(self):
        self.lesson.topic = 'Legacy topic'
        self.lesson.save(update_fields=['topic'])
        topic_url = self.url('topics', lesson=self.lesson)
        self.assertEqual(self.client.get(topic_url).status_code, 404)
        self.assertEqual(self.client.post(topic_url, {'topic': 'New topic', 'expected_version': 1}).status_code, 404)
        self.assertNotContains(self.client.get(reverse('academics:teaching-group', args=[self.group.pk])), 'Legacy topic')
        grade_url = self.url('grades', lesson=self.lesson)
        self.assertContains(self.client.get(grade_url), self.student.full_name)
        self.assertNotContains(self.client.get(grade_url), 'Legacy topic')
        key = f'score_{self.roster.pk}'
        self.assertEqual(self.client.post(grade_url, {key: 70, 'expected_version': 2}).status_code, 409)
        self.assertEqual(self.client.post(grade_url, {key: 101, 'expected_version': 1}).status_code, 400)
        self.assertEqual(self.client.post(grade_url, {key: 70, 'expected_version': 1}).status_code, 302)
        exam_url = self.url('exams', lesson=self.lesson)
        self.assertEqual(self.client.post(exam_url, {key: 91, 'title': 'Oraliq', 'expected_version': 2}).status_code, 302)
        self.assertEqual(LessonExam.objects.get(session=self.lesson).title, 'Oraliq')
        self.roster.refresh_from_db()
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.topic, 'Legacy topic')
        self.assertEqual((self.roster.grade, self.roster.exam_score, self.roster.mark), (70, 91, 'unmarked'))
        self.assertEqual(AuditEvent.objects.filter(action__startswith='learning.').count(), 2)

    def test_grades_lock_seven_days_after_lesson(self):
        from .models import LessonSession
        key = f'score_{self.roster.pk}'
        grade_url = self.url('grades', lesson=self.lesson)
        LessonSession.objects.filter(pk=self.lesson.pk).update(local_date=self.today - timedelta(days=7))
        self.assertEqual(self.client.post(grade_url, {key: 60, 'expected_version': 1}).status_code, 302)
        LessonSession.objects.filter(pk=self.lesson.pk).update(local_date=self.today - timedelta(days=8))
        page = self.client.get(grade_url)
        self.assertContains(page, 'faqat ko‘rish uchun')
        self.assertNotContains(page, '>Saqlash</button>')
        self.assertEqual(self.client.post(grade_url, {key: 90, 'expected_version': 2}).status_code, 400)
        self.roster.refresh_from_db()
        self.assertEqual(self.roster.grade, 60)
        exam_url = self.url('exams', lesson=self.lesson)
        self.assertEqual(self.client.post(exam_url, {key: 80, 'title': 'Yakuniy', 'expected_version': 2}).status_code, 302)

    def test_permissions_and_future_scores(self):
        self.assertEqual(self.client.post(self.url('grades', lesson=self.future), {'expected_version': 1}).status_code, 404)
        future_row = self.future.roster.get()
        self.assertEqual(self.client.post(self.url('exams', lesson=self.future),
            {'title': 'Rejadagi imtihon', 'expected_version': 1, f'score_{future_row.pk}': 99}).status_code, 302)
        future_row.refresh_from_db()
        self.assertIsNone(future_row.exam_score)
        for section in ('grades', 'materials', 'exams'):
            foreign = self.url(section, group=self.foreign_group)
            self.assertEqual(self.client.get(foreign).status_code, 404)
            self.assertEqual(self.client.post(foreign).status_code, 404)
        self.login_as(self.admin)
        self.assertEqual(self.client.get(self.url('materials')).status_code, 403)

    def test_material_safe_url_archiving_and_duplicates(self):
        url = self.url('materials')
        data = {'title': 'Dars videolari', 'kind': 'online_lesson', 'url': 'javascript:alert(1)'}
        self.assertEqual(self.client.post(url, data).status_code, 400)
        data['url'] = 'https://example.org/lesson'
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(self.client.post(url, data).status_code, 400)
        item = StudyMaterial.objects.get(group=self.group)
        self.assertContains(self.client.get(url), 'href="https://example.org/lesson"')
        other_item = StudyMaterial.objects.create(group=self.foreign_group, **data)
        self.assertEqual(self.client.post(f'{url}?material={other_item.pk}', data).status_code, 404)
        self.assertEqual(self.client.post(f'{url}?material={item.pk}', {
            **data, 'archived': 'on', 'expected_version': 1}).status_code, 302)
        self.assertNotContains(self.client.get(url), 'href="https://example.org/lesson"')


@override_settings(SECURE_SSL_REDIRECT=False)
class ParallelMaterialTests(DataMixin, TransactionTestCase):
    def test_only_one_update_of_a_material_version_is_saved(self):
        self.setUpTestData()
        item = StudyMaterial.objects.create(group=self.group, title='Initial material',
            kind='online_lesson', url='https://example.org/lesson')
        url = reverse('academics:group-learning', args=[self.group.pk, 'materials']) + f'?material={item.pk}'
        barrier = Barrier(2, timeout=10)

        def update(title):
            close_old_connections()
            try:
                client = self.login_as(self.teacher, Client())
                barrier.wait()
                return client.post(url, {'title': title, 'kind': item.kind, 'url': item.url,
                    'expected_version': 1}).status_code
            finally:
                close_old_connections()

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(update, ['Version A', 'Version B'])), [302, 409])
        item.refresh_from_db()
        self.assertEqual(item.version, 2)
        self.assertEqual(AuditEvent.objects.filter(action='learning.material.saved').count(), 1)
