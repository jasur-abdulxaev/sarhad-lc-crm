"""The administrator's timetable (D64)."""
from datetime import datetime, time, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import lessons
from .models import Course, LessonSession, Room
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
        first, second = (self.columns()[name] for name in ('A-xona', 'B-xona'))
        self.assertEqual([hour['label'] for hour in page.context['hours']][:2], ['08:00', '09:00'])
        self.assertEqual((first['lessons'][0]['top'], first['lessons'][0]['height']), (88, 3 * 88))  # one hour is 88 px
        self.assertEqual((second['lessons'][0]['top'], second['lessons'][0]['height']), (3 * 88, 88 + 44))
        self.assertEqual([slot['label'] for slot in first['free']][:2], ['08:00–09:00', '12:00–15:00'])
        self.assertIn(f'date={self.today}&room={self.b.pk}&starts_at=08%3A00&ends_at=11%3A00', second['free'][0]['url'])
        self.assertEqual(first['lessons'][0]['tone'], second['lessons'][0]['tone'])  # one subject, one colour
        type(self.group).objects.filter(pk=self.foreign_group.pk).update(course=Course.objects.create(name='Tarix'))
        columns = self.columns()
        self.assertNotEqual(columns['A-xona']['lessons'][0]['tone'], columns['B-xona']['lessons'][0]['tone'])
        self.assertContains(page, 'Zaxira xona')
        self.assertEqual([room['name'] for room in page.context['idle_rooms']], ['Zaxira xona'])

    def test_rooms_with_lessons_that_day_come_first(self):
        tomorrow = self.today + timedelta(days=1 if self.today.weekday() < 6 else -1)
        LessonSession.objects.filter(pk=self.foreign.pk).update(local_date=tomorrow)
        self.assertEqual(list(self.columns(view='day', date=tomorrow)), ['B-xona', 'A-xona'])
        self.assertEqual(list(self.columns()), ['A-xona', 'B-xona'])

    def test_free_slots_fit_between_lessons_and_never_lie_in_the_past(self):
        self.lesson(group_id=self.foreign_group.pk, room_id=self.b.pk, starts_at=time(9, 45), ends_at=time(10, 20))
        labels = lambda: [slot['label'].split('–')[0] for slot in self.columns()['B-xona']['free']]  # noqa: E731
        # 10:20–11:00 is free for 40 minutes; the rest of 12:00 starts when the lesson ends.
        self.assertEqual(labels()[:5], ['08:00', '09:00', '10:20', '12:30', '13:00'])
        self.now = self.at(9, 1)
        self.assertEqual(labels()[0], '10:20')
        LessonSession.objects.filter(group=self.foreign_group, starts_at=time(9, 45)).update(starts_at=time(9, 20))
        self.now = self.at(8)
        self.assertNotIn('09:00', labels())  # 20 minutes is not a lesson

    def test_grid_is_the_working_day_and_names_lessons_outside_it(self):
        self.lesson(room_id=self.idle.pk, starts_at=time(5), ends_at=time(6))
        late = self.lesson(room_id=self.idle.pk, starts_at=time(19, 30), ends_at=time(21))
        for view in ('day', 'week', 'odd' if self.today.weekday() in (0, 2, 4) else 'day'):
            page = self.client.get(URL, {'view': view})
            labels = [hour['label'] for hour in page.context['hours']]
            self.assertNotIn('05:00', labels)
            self.assertEqual([row['begin'] for row in page.context['outside']], [5 * 60])
            self.assertContains(page, '05:00–06:00')
        page = self.client.get(URL)
        labels = [hour['label'] for hour in page.context['hours']]
        self.assertEqual((labels[0], labels[-1], len(labels)), ('08:00', '20:00', 13))
        card = next(row for column in page.context['columns'] for row in column['lessons'] if row['id'] == late.pk)
        self.assertEqual(card['height'], 44)  # drawn until closing time, the text still says 21:00
        self.assertTrue(all(slot['label'].split('–')[1] <= '20:00' for slot in page.context['columns'][0]['free']))

    def test_forms_accept_only_working_hours(self):
        lesson = {'group_id': self.group.pk, 'room_id': self.idle.pk, 'local_date': self.today}
        url = reverse('academics:lesson-create')
        for starts, ends in (('02:00', '04:00'), ('07:59', '09:00'), ('19:00', '20:01')):
            self.assertContains(self.client.post(url, {**lesson, 'starts_at': starts, 'ends_at': ends}), 'Markaz 08:00 dan 20:00 gacha', status_code=400)
        self.assertEqual(self.client.post(url, {**lesson, 'starts_at': '18:30', 'ends_at': '20:00'}).status_code, 302)
        schedule = {'group_id': self.group.pk, 'room_id': self.idle.pk, 'weekdays': [6], 'start_date': self.today,
                    'end_date': self.today + timedelta(days=7), 'starts_at': '02:00', 'ends_at': '04:00'}
        self.assertContains(self.client.post(reverse('academics:schedule-create'), schedule), 'Markaz 08:00 dan', status_code=400)
        page = self.client.post(reverse('academics:create', args=['groups']), {'name': 'Tungi', 'starts_at': '02:00', 'ends_at': '04:00'})
        self.assertIn('starts_at', page.context['form'].errors)
        self.assertContains(self.client.get(url), 'min="08:00"')

    def test_cancelled_lesson_stays_visible_and_frees_the_room(self):
        lessons.cancel_session(actor=self.admin, session_id=self.long.pk, expected_version=1, reason='Bayram')
        self.lesson(starts_at=time(9), ends_at=time(10))
        column = self.columns()['A-xona']
        self.assertEqual([(row['live'], row['lanes']) for row in sorted(column['lessons'], key=lambda row: row['live'])], [(False, 2), (True, 2)])
        self.assertIn('10:00', column['free'][1]['label'])
        page = self.client.get(URL)
        self.assertContains(page, 'Bekor qilingan')
        self.assertEqual((page.context['total'], page.context['cancelled']), (2, 1))

    def test_now_and_attendance(self):
        self.now = self.at(10)
        column = self.columns()['A-xona']
        row = column['lessons'][0]
        self.assertEqual((row['now'], bool(row['missing']), column['now']), (True, True, 2 * 88))
        self.now = self.at(8)
        self.assertFalse(self.columns()['A-xona']['lessons'][0]['missing'])

    def test_odd_and_even_days(self):
        monday = self.today + timedelta(days=7 - self.today.weekday())
        for offset in (0, 2, 4):
            self.lesson(local_date=monday + timedelta(days=offset), starts_at=time(14), ends_at=time(15, 30))
        self.lesson(local_date=monday + timedelta(days=2), group_id=self.foreign_group.pk, room_id=self.b.pk, starts_at=time(16), ends_at=time(17))
        self.lesson(local_date=monday + timedelta(days=1), room_id=self.idle.pk, starts_at=time(9), ends_at=time(10))
        odd = self.columns(view='odd', date=monday)
        self.assertEqual([(len(odd[name]['lessons']), odd[name]['lessons'][0]['days']) for name in ('A-xona', 'B-xona')], [(1, ''), (1, 'Cho')])
        self.assertEqual(odd['Zaxira xona']['lessons'], [])
        self.assertEqual([name for name, column in self.columns(view='even', date=monday).items() if column['lessons']], ['Zaxira xona'])
        # A free slot opens a new group on all three days.
        page = self.client.get(odd['Zaxira xona']['free'][0]['url'])
        self.assertEqual(page.context['form']['planned_weekdays'].value(), [0, 2, 4])
        self.assertContains(page, f'value="{monday}"')
        self.assertFalse(any(column['free'] for column in self.columns(view='odd', date=self.today - timedelta(days=7)).values()))

    def test_sunday_is_always_in_the_week(self):
        names = [column['name'] for column in self.client.get(URL, {'view': 'week'}).context['columns']]
        self.assertEqual((len(names), names[-1]), (7, 'Yakshanba'))

    def test_week_and_filters(self):
        page = self.client.get(URL, {'view': 'week'})
        self.assertContains(page, self.foreign_group.name)
        page = self.client.get(URL, {'view': 'week', 'teacher': self.teacher.pk})
        self.assertNotContains(page, self.foreign_group.name)
        self.assertNotContains(page, 'cal-free')  # another teacher's lesson may be hidden, so nothing is called free
        page = self.client.get(URL, {'view': 'week', 'room': self.b.pk})
        self.assertNotContains(page, f'<b>{self.group.name}</b>')
        for query in ({'view': 'week', 'date': 'x', 'room': 'x', 'teacher': '1'}, {'view': 'day', 'date': '0001-01-01'},
                      {'view': 'week', 'date': '9999-12-31'}):
            self.assertEqual(self.client.get(URL, query).status_code, 200)
        self.assertContains(self.client.get(URL, {'view': 'week', 'date': '2100-01-01'}), 'Bu hafta dars yo‘q')

    def test_list_stays_and_teacher_keeps_own_page(self):
        self.assertTemplateUsed(self.client.get(URL, {'view': 'list'}), 'academics/lessons.html')
        self.assertTemplateUsed(self.client.get(URL, {'when': 'past'}), 'academics/lessons.html')
        self.login_as(self.teacher)
        for query in ({}, {'view': 'day'}, {'view': 'odd'}, {'view': 'week'}):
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
