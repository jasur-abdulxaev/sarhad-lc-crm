"""The administrator's timetable (D64)."""
from datetime import datetime, time, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import lessons
from .models import Enrollment, LessonSession, Room
from .tests import DataMixin

URL = '/center/lessons/'


@override_settings(SECURE_SSL_REDIRECT=False)
class TimetableTests(DataMixin, TestCase):
    def setUp(self):
        self.a, self.b, self.idle = (Room.objects.create(name=name, capacity=30) for name in ('A-xona', 'B-xona', 'Zaxira xona'))
        self.long = self.lesson(starts_at=time(9), ends_at=time(12))
        self.foreign = self.lesson(group_id=self.foreign_group.pk, room_id=self.b.pk, starts_at=time(11), ends_at=time(12, 30))
        self.login_as(self.admin)
        clock = patch('academics.timetable.timezone')
        clock.start().localtime.side_effect = lambda: self.now
        self.addCleanup(clock.stop)
        self.now = self.at(8)

    def at(self, hour, minute=0):
        return datetime.combine(self.today, time(hour, minute), timezone.get_current_timezone())

    def lesson(self, **kwargs):
        return lessons.create_session(**{'actor': self.admin, 'group_id': self.group.pk, 'room_id': self.a.pk,
            'local_date': self.today, 'starts_at': time(9), 'ends_at': time(10), **kwargs})

    def columns(self, **query):
        return {column['name']: column for column in self.client.get(URL, query).context['columns']}

    def test_day_shows_course_group_teacher_and_covers_long_lessons(self):
        page = self.client.get(URL)
        self.assertTemplateUsed(page, 'academics/timetable.html')
        for text in (self.group.name, self.group.course.name, self.foreign_group.name, 'A-xona', 'B-xona',
                     self.teacher.get_full_name() or self.teacher.username, '09:00–12:00', f'/{self.group.capacity}<span'):
            self.assertContains(page, text)
        first, second = self.columns()['A-xona']['cells'], self.columns()['B-xona']['cells']
        self.assertEqual([slot['time'] for slot in page.context['grid']], [time(9), time(11)])
        self.assertEqual((first[0]['span'], first[1]), (2, None))  # 09:00–12:00 also covers the 11:00 row
        self.assertIn(f'date={self.today}&room={self.b.pk}&starts_at=09%3A00', second[0]['free']['url'])
        self.assertIsNone(second[1]['free'])
        self.assertContains(page, 'Zaxira xona')
        self.assertEqual([room['name'] for room in page.context['idle_rooms']], ['Zaxira xona'])

    def test_rooms_with_lessons_that_day_come_first(self):
        tomorrow = self.today + timedelta(days=1 if self.today.weekday() < 6 else -1)
        LessonSession.objects.filter(pk=self.foreign.pk).update(local_date=tomorrow)
        self.assertEqual(list(self.columns(view='day', date=tomorrow)), ['B-xona', 'A-xona'])
        self.assertEqual(list(self.columns()), ['A-xona', 'B-xona'])

    def test_free_slot_stops_before_the_next_lesson_and_in_the_past(self):
        self.lesson(group_id=self.foreign_group.pk, room_id=self.b.pk, starts_at=time(9, 45), ends_at=time(10, 30))
        cells = self.columns()['B-xona']['cells']
        self.assertEqual(cells[0]['free']['until'], '09:45')
        self.now = self.at(9, 1)
        self.assertIsNone(self.columns()['B-xona']['cells'][0]['free'])
        LessonSession.objects.filter(group=self.foreign_group, starts_at=time(9, 45)).update(starts_at=time(9, 20))
        self.now = self.at(8)
        self.assertIsNone(self.columns()['B-xona']['cells'][0]['free'])  # 20 minutes is not a lesson

    def test_cancelled_lesson_stays_visible_and_frees_the_room(self):
        lessons.cancel_session(actor=self.admin, session_id=self.long.pk, expected_version=1, reason='Bayram')
        cell = self.columns()['A-xona']['cells'][0]
        self.assertEqual((len(cell['lessons']), cell['span']), (1, 1))
        self.assertTrue(cell['free'])
        page = self.client.get(URL)
        self.assertContains(page, 'Bekor qilingan')
        self.assertEqual((page.context['total'], page.context['cancelled']), (1, 1))

    def test_now_attendance_and_fullness(self):
        self.now = self.at(10)
        row = self.columns()['A-xona']['cells'][0]['lessons'][0]
        self.assertEqual((row['now'], bool(row['missing']), row['level']), (True, True, 'half'))  # one pupil of two
        self.group.capacity = Enrollment.objects.filter(group=self.group).count()
        self.group.save(update_fields=['capacity'])
        self.assertEqual(self.columns()['A-xona']['cells'][0]['lessons'][0]['level'], 'full')
        self.now = self.at(8)
        self.assertFalse(self.columns()['A-xona']['cells'][0]['lessons'][0]['missing'])

    def test_week_and_filters(self):
        page = self.client.get(URL, {'view': 'week'})
        self.assertGreaterEqual(len(page.context['columns']), 6)
        self.assertContains(page, self.foreign_group.name)
        page = self.client.get(URL, {'view': 'week', 'teacher': self.teacher.pk})
        self.assertNotContains(page, self.foreign_group.name)
        self.assertNotContains(page, 'tt-free')  # another teacher's lesson may be hidden, so nothing is called free
        page = self.client.get(URL, {'view': 'week', 'room': self.b.pk})
        self.assertNotContains(page, self.group.name + '</strong>')
        for query in ({'view': 'week', 'date': 'x', 'room': 'x', 'teacher': '1'}, {'view': 'day', 'date': '0001-01-01'},
                      {'view': 'week', 'date': '9999-12-31'}):
            self.assertEqual(self.client.get(URL, query).status_code, 200)
        self.assertContains(self.client.get(URL, {'view': 'week', 'date': '2100-01-01'}), 'Bu hafta dars yo‘q')

    def test_list_stays_and_teacher_keeps_own_page(self):
        self.assertTemplateUsed(self.client.get(URL, {'view': 'list'}), 'academics/lessons.html')
        self.assertTemplateUsed(self.client.get(URL, {'when': 'past'}), 'academics/lessons.html')
        self.login_as(self.teacher)
        for query in ({}, {'view': 'day'}, {'view': 'week'}):
            page = self.client.get(URL, query)
            self.assertTemplateUsed(page, 'academics/lessons.html')
            self.assertNotContains(page, self.foreign_group.name)
            self.assertNotContains(page, '>Hafta</a>')

    def test_free_slot_opens_filled_forms(self):
        slot = {'date': self.today.isoformat(), 'room': self.b.pk, 'starts_at': '09:00', 'ends_at': '10:30'}
        page = self.client.get(reverse('academics:lesson-create'), slot)
        self.assertEqual(page.context['form']['room_id'].value(), self.b.pk)
        for text in (f'value="{self.today}"', 'value="09:00', 'value="10:30', 'Shu vaqtga yangi guruh ochish'):
            self.assertContains(page, text)
        page = self.client.get(page.context['extra_action_url'])
        self.assertEqual(page.context['form']['planned_weekdays'].value(), [self.today.weekday()])
        self.assertContains(page, 'value="09:00')
        self.assertContains(page, f'value="{self.today}"')
        for url in (reverse('academics:lesson-create'), reverse('academics:create', args=['groups'])):
            self.assertEqual(self.client.get(url, {'date': 'x', 'room': 'x', 'starts_at': '99', 'ends_at': ''}).status_code, 200)

    def test_lesson_page_links_back_and_to_actions(self):
        url = reverse('academics:lesson-detail', args=[self.long.pk])
        page = self.client.get(url)
        cancel = reverse('academics:lesson-cancel', args=[self.long.pk])
        for text in (cancel, f'?view=day&amp;date={self.today}', 'Rejalashtirilgan'):
            self.assertContains(page, text)
        self.assertRedirects(self.client.post(cancel, {'expected_version': 1, 'reason': 'Bayram'}), f'{URL}?view=day&date={self.today}')
        self.login_as(self.teacher)
        self.assertNotContains(self.client.get(reverse('academics:lesson-detail', args=[self.long.pk])), cancel)

    def test_number_of_queries_does_not_grow(self):
        def count():
            from django.db import connection
            from django.test.utils import CaptureQueriesContext
            with CaptureQueriesContext(connection) as seen:
                self.client.get(URL, {'view': 'week'})
            return len(seen)
        before = count()
        for offset in range(1, 4):
            self.lesson(local_date=self.today + timedelta(days=offset))
        self.assertEqual(count(), before)
