from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta, timezone as dt_timezone
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings
from django.urls import reverse

from . import lessons, services
from .models import (AuditEvent, Enrollment, LessonSchedule, LessonSession, Room, SessionRoster, Student,
                     TeachingAssignment)
from .services import Conflict
from .tests import DataMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class LessonTests(DataMixin, TestCase):
    def setUp(self):
        self.room = Room.objects.create(name='A', capacity=4)
        self.session = self.create()

    def create(self, **kwargs):
        return lessons.create_session(**{'actor': self.admin, 'group_id': self.group.pk,
            'room_id': self.room.pk, 'local_date': self.today,
            'starts_at': time(9), 'ends_at': time(10), **kwargs})

    def mark(self, **kwargs):
        return lessons.mark_attendance(**{'actor': self.teacher, 'session_id': self.session.pk,
            'expected_version': 1, 'marks': {str(self.student.pk): 'present'}, **kwargs})

    def test_today_edit_conflict_audit(self):
        self.mark()
        self.assertEqual(SessionRoster.objects.get(session=self.session).mark, 'present')
        with self.assertRaises(Conflict):
            self.mark()
        self.mark(expected_version=2, marks={str(self.student.pk): 'absent'})
        event = AuditEvent.objects.filter(action='attendance.saved').first()
        self.assertEqual(event.changes['before'][str(self.student.pk)], 'present')
        self.assertEqual(event.changes['after'][str(self.student.pk)], 'absent')

    def test_owner_sees_group_roster_without_daily_controls(self):
        # D40 owner review 2026-12-21: the owner oversees a group; settings, coins and setup stay with the admin.
        url = reverse('academics:detail', args=['groups', self.group.pk])
        self.login_as(self.owner)
        page = self.client.get(url)
        self.assertEqual(page.status_code, 200)
        self.assertNotIn('rows', page.context)
        for text in ('Guruh sozlamalari', 'Coin berish', 'Davomat va coin', reverse('academics:relation-add', args=[self.group.pk, 'enrollments'])):
            self.assertNotContains(page, text)
        self.assertContains(page, 'Guruh o‘quvchilari')
        self.assertContains(page, self.student.full_name)
        self.login_as(self.admin)
        admin_page = self.client.get(url)
        self.assertContains(admin_page, 'Guruh sozlamalari')
        self.assertIn('rows', admin_page.context)

    def test_audit_list_reads_in_plain_words(self):
        self.mark()
        self.login_as(self.owner)
        page = self.client.get(reverse('academics:audit'))
        self.assertContains(page, 'Davomat saqlandi')
        self.assertNotContains(page, 'attendance.saved')
        self.assertNotContains(page, str(self.session.pk))

    def test_teacher_cannot_access_lessons_outside_group_active_dates(self):
        self.login_as(self.teacher)
        for dates in [{'end_date': self.today - timedelta(days=1)},
                      {'start_date': self.today + timedelta(days=1), 'end_date': None}]:
            type(self.group).objects.filter(pk=self.group.pk).update(**dates)
            self.assertEqual(self.client.get(reverse('academics:lesson-detail', args=[self.session.pk])).status_code, 404)
            with self.assertRaises(Http404):
                self.mark()
        self.assertEqual(SessionRoster.objects.get(session=self.session).mark, 'unmarked')

    def test_lesson_list_date_room_filter_respects_teacher_scope(self):
        foreign_room = Room.objects.create(name='Foreign schedule room', capacity=4)
        future_room = Room.objects.create(name='Tomorrow schedule room', capacity=4)
        tomorrow = self.today + timedelta(days=1)
        future = self.create(local_date=tomorrow, room_id=future_room.pk)
        foreign = self.create(group_id=self.foreign_group.pk, room_id=foreign_room.pk)
        url = reverse('academics:lessons')

        self.login_as(self.teacher)
        response = self.client.get(url, {'day': 'today'})
        self.assertEqual([row['id'] for row in response.context['page']], [self.session.pk])
        self.assertNotContains(response, foreign_room.name)
        response = self.client.get(url, {'date': tomorrow.isoformat(), 'room': future_room.pk})
        self.assertEqual([row['id'] for row in response.context['page']], [future.pk])
        self.assertEqual(response.context['selected_date'], tomorrow)
        self.assertEqual(list(self.client.get(url, {'room': foreign_room.pk}).context['page']), [])
        invalid = self.client.get(url, {'date': '2026-02-30'})
        self.assertTrue(invalid.context['filter_errors'])
        self.assertEqual(list(invalid.context['page']), [])

        self.login_as(self.admin)
        response = self.client.get(url, {'date': self.today.isoformat(), 'room': foreign_room.pk})
        self.assertEqual([row['id'] for row in response.context['page']], [foreign.pk])

    def test_lesson_list_starts_today_and_flags_unmarked_past_lessons(self):
        past = self.create(local_date=self.today + timedelta(days=1), starts_at=time(15), ends_at=time(16))
        LessonSession.objects.filter(pk=past.pk).update(local_date=self.today - timedelta(days=3))
        url = reverse('academics:lessons')
        self.login_as(self.admin)
        response = self.client.get(url, {'view': 'list'})
        self.assertEqual([row['id'] for row in response.context['page']], [self.session.pk])
        response = self.client.get(url, {'when': 'past'})
        self.assertEqual([row['id'] for row in response.context['page']], [past.pk])
        self.assertContains(response, 'Davomat belgilanmagan · 1')
        dashboard = self.client.get('/')
        self.assertNotContains(dashboard, 'Kursdan birinchi darsgacha')
        self.assertEqual((dashboard.context['overview']['today'], dashboard.context['overview']['unmarked']), (1, 1))
        self.assertContains(dashboard, '?when=past')
        # Owner 2026-12-21: the management home shows the centre at a glance and today's lessons.
        overview = dashboard.context['overview']
        self.assertEqual([lesson['id'] for lesson in overview['lessons']], [self.session.pk])
        self.assertEqual(overview['lesson_day'], self.today)
        for label in ('Faol o‘quvchilar', 'Bu oy tushgan', 'Qarzdorlar', 'Belgilanmagan davomat', 'Bugungi darslar'):
            self.assertContains(dashboard, label)
        self.assertContains(dashboard, 'class="app-sidebar app-rail rail-compact"')

    def test_yesterday_tomorrow_and_midnight(self):
        for offset in [-1, 1]:
            LessonSession.objects.filter(pk=self.session.pk).update(local_date=self.today + timedelta(days=offset))
            with self.assertRaises(PermissionDenied):
                self.mark()
        LessonSession.objects.filter(pk=self.session.pk).update(local_date=self.today)
        before = datetime.combine(self.today, time(18, 59, 59), dt_timezone.utc)
        with patch('academics.lessons.timezone.now', return_value=before):
            self.mark()
        with patch('academics.lessons.timezone.now', return_value=before + timedelta(seconds=1)):
            with self.assertRaises(PermissionDenied):
                self.mark(expected_version=2)

    def test_scope_and_bulk_atomicity(self):
        with self.assertRaises(Http404):
            self.mark(actor=self.other)
        with self.assertRaises(ValidationError):
            self.mark(marks={str(self.student.pk): 'present', str(self.foreign.pk): 'absent'})
        self.assertEqual(SessionRoster.objects.get(session=self.session).mark, 'unmarked')
        with self.assertRaises(ValidationError):
            self.mark(marks={str(self.student.pk): 'invalid'})
        self.teacher.is_active = False
        self.teacher.save()
        with self.assertRaises(Http404):
            self.mark()

    def test_admin_reason_past_and_future(self):
        LessonSession.objects.filter(pk=self.session.pk).update(local_date=self.today - timedelta(days=1))
        with self.assertRaises(ValidationError):
            self.mark(actor=self.admin)
        self.mark(actor=self.admin, reason='Daftardagi xatoni tuzatish')
        LessonSession.objects.filter(pk=self.session.pk).update(local_date=self.today + timedelta(days=1))
        with self.assertRaises(PermissionDenied):
            self.mark(actor=self.admin, expected_version=2, reason='Kelajak')

    def test_cancel_makeup_roster_history(self):
        lessons.cancel_session(actor=self.admin, session_id=self.session.pk, expected_version=1, reason='Ko‘chirish')
        with self.assertRaises(PermissionDenied):
            self.mark(expected_version=2)
        makeup = self.create(local_date=self.today + timedelta(days=1), makeup_for=self.session.pk)
        Enrollment.objects.filter(group=self.group).update(leave_date=self.today)
        self.assertEqual(makeup.roster.get().student_id, self.student.pk)
        with self.assertRaises(ValidationError):
            self.create(local_date=self.today + timedelta(days=2), makeup_for=self.session.pk)

    def test_new_enrollment_updates_only_eligible_future_rosters(self):
        from_day = self.today + timedelta(days=1)
        until_day = self.today + timedelta(days=2)
        upcoming = self.create(local_date=from_day)
        cancelled = self.create(local_date=until_day)
        lessons.cancel_session(actor=self.admin, session_id=cancelled.pk, expected_version=1, reason='Sinov')
        later = self.create(local_date=self.today + timedelta(days=3))
        student = Student.objects.create(internal_code='LATE-JOIN', full_name='New roster student',
            parent_contact_name='Guardian Demo', parent_contact='+999000000003')
        self.login_as(self.admin)
        url = reverse('academics:relation-add', args=[self.group.pk, 'enrollments'])
        # D36: joining before today's 09:00–10:00 lesson ends adds the student to it as well.
        with patch('academics.services._tashkent_now', return_value=self.at(9, 30)):
            self.assertEqual(self.client.post(url, {
                'student': student.pk, 'join_date': self.today.isoformat(), 'leave_date': until_day.isoformat(),
            }).status_code, 302)

        self.assertEqual(set(SessionRoster.objects.filter(student=student).values_list('session_id', flat=True)),
                         {self.session.pk, upcoming.pk})
        upcoming.refresh_from_db()
        self.session.refresh_from_db()
        later.refresh_from_db()
        self.assertEqual((upcoming.version, self.session.version, later.version), (2, 2, 1))

    def at(self, hour, minute=0):
        return datetime.combine(self.today, time(hour, minute), tzinfo=lessons.ZoneInfo('Asia/Tashkent'))

    def test_new_enrollment_skips_today_lesson_that_already_ended(self):
        student = Student.objects.create(internal_code='AFTER-END', full_name='After lesson student',
            parent_contact_name='Guardian Demo', parent_contact='+999000000004')
        Enrollment.objects.filter(group=self.group).update(leave_date=self.today)
        with patch('academics.services._tashkent_now', return_value=self.at(10, 0)):
            services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=student, join_date=self.today)
        self.assertFalse(SessionRoster.objects.filter(student=student).exists())
        self.session.refresh_from_db()
        self.assertEqual(self.session.version, 1)

    def test_closing_enrollment_preserves_past_today_and_future_results(self):
        upcoming = self.create(local_date=self.today + timedelta(days=1))
        with_grade = self.create(local_date=self.today + timedelta(days=2))
        with_mark = self.create(local_date=self.today + timedelta(days=3))
        cancelled = self.create(local_date=self.today + timedelta(days=4))
        with_grade.roster.update(grade=0)
        with_mark.roster.update(mark='present')
        lessons.cancel_session(actor=self.admin, session_id=cancelled.pk, expected_version=1, reason='Sinov')
        self.mark()
        membership = Enrollment.objects.get(group=self.group, student=self.student)
        self.login_as(self.admin)
        url = reverse('academics:period-close', args=['enrollments', membership.pk])
        self.assertEqual(self.client.post(url, {'end_date': self.today.isoformat(),
            'expected_version': membership.version, 'reason': 'Sinov guruhdan chiqish'}).status_code, 302)

        self.assertFalse(upcoming.roster.filter(student=self.student).exists())
        self.assertEqual(self.session.roster.get(student=self.student).mark, 'present')
        self.assertEqual(with_grade.roster.get(student=self.student).grade, 0)
        self.assertEqual(with_mark.roster.get(student=self.student).mark, 'present')
        self.assertTrue(cancelled.roster.filter(student=self.student).exists())
        upcoming.refresh_from_db()
        with_grade.refresh_from_db()
        self.assertEqual((upcoming.version, with_grade.version), (2, 1))

    def test_collisions_adjacent_and_validation(self):
        with self.assertRaises(ValidationError):
            self.create(starts_at=time(9, 30), ends_at=time(10, 30))
        self.create(starts_at=time(10), ends_at=time(11))
        for data in [{'starts_at': time(23), 'ends_at': time(1)},
                     {'local_date': self.today - timedelta(days=1)}, {'actor': self.teacher}]:
            with self.assertRaises((ValidationError, PermissionDenied)):
                self.create(**data)

    def test_teacher_and_room_collisions_independent_of_group(self):
        from .models import TeachingAssignment
        second_room = Room.objects.create(name='B', capacity=4)
        TeachingAssignment.objects.filter(group=self.foreign_group).update(teacher=self.teacher)
        with self.assertRaises(ValidationError):
            self.create(group_id=self.foreign_group.pk, room_id=second_room.pk)
        TeachingAssignment.objects.filter(group=self.foreign_group).update(teacher=self.other)
        with self.assertRaises(ValidationError):
            self.create(group_id=self.foreign_group.pk)
        self.create(group_id=self.foreign_group.pk, room_id=second_room.pk)

    def replace_teacher(self, start_date):
        assignment = TeachingAssignment.objects.get(group=self.group, teacher=self.teacher)
        services.close_period(actor=self.admin, model=TeachingAssignment, pk=assignment.pk,
            end_date=start_date - timedelta(days=1), expected_version=assignment.version, reason='Almashuv')
        return services.add_assignment(actor=self.admin, group_id=self.group.pk, teacher=self.other,
                                       start_date=start_date)

    def test_teacher_replacement_moves_future_unmarked_lessons(self):
        tomorrow = self.today + timedelta(days=1)
        future = self.create(local_date=tomorrow)
        later = self.create(local_date=self.today + timedelta(days=2))
        self.replace_teacher(tomorrow)

        self.session.refresh_from_db()
        future.refresh_from_db()
        later.refresh_from_db()
        self.assertEqual(self.session.teacher_id, self.teacher.pk)
        self.assertEqual((future.teacher_id, later.teacher_id), (self.other.pk, self.other.pk))
        self.assertEqual((future.version, later.version), (2, 2))
        self.assertTrue(AuditEvent.objects.filter(action='lesson.teacher_changed', entity_id=future.pk).exists())
        # On the lesson day the replacement teacher can open and mark it; the former one cannot.
        tomorrow_noon = datetime.combine(tomorrow, time(12), tzinfo=lessons.ZoneInfo('Asia/Tashkent'))
        with patch('academics.lessons.timezone.now', return_value=tomorrow_noon), \
                patch('academics.selectors.timezone.localdate', return_value=tomorrow):
            lessons.mark_attendance(actor=self.other, session_id=future.pk, expected_version=2,
                                    marks={str(self.student.pk): 'present'})
            with self.assertRaises(Http404):
                lessons.mark_attendance(actor=self.teacher, session_id=later.pk, expected_version=2,
                                        marks={str(self.student.pk): 'present'})

    def test_teacher_replacement_rejects_new_teacher_collision(self):
        tomorrow = self.today + timedelta(days=1)
        future = self.create(local_date=tomorrow)
        foreign_room = Room.objects.create(name='B', capacity=4)
        lessons.create_session(actor=self.admin, group_id=self.foreign_group.pk, room_id=foreign_room.pk,
                               local_date=tomorrow, starts_at=time(9, 30), ends_at=time(10, 30))
        with self.assertRaises(ValidationError):
            self.replace_teacher(tomorrow)
        future.refresh_from_db()
        self.assertEqual(future.teacher_id, self.teacher.pk)
        self.assertFalse(TeachingAssignment.objects.filter(group=self.group, teacher=self.other).exists())

    def test_capacity_and_assignment_checks(self):
        self.room.capacity = 1
        self.room.save()
        with self.assertRaises(ValidationError):
            self.create(starts_at=time(11), ends_at=time(12))
        self.room.capacity = 4
        self.room.save()
        self.group.assignments.update(end_date=self.today - timedelta(days=1))
        with self.assertRaises(Http404):
            self.mark()
        with self.assertRaises(ValidationError):
            self.create(starts_at=time(11), ends_at=time(12))

    def test_schedule_revision_preserves_today_and_roster(self):
        schedule = lessons.create_schedule(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
            weekday=self.today.weekday(), start_date=self.today, end_date=self.today + timedelta(days=14),
            starts_at=time(11), ends_at=time(12))
        original = LessonSession.objects.get(schedule=schedule, local_date=self.today)
        lessons.mark_attendance(actor=self.teacher, session_id=original.pk, expected_version=1,
            marks={str(self.student.pk): 'present'})
        lessons.create_schedule(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
            weekday=self.today.weekday(), start_date=self.today + timedelta(days=1),
            end_date=self.today + timedelta(days=14), starts_at=time(12), ends_at=time(13),
            replace_id=schedule.pk, expected_version=1, reason='Yangi vaqt')
        original.refresh_from_db()
        self.assertEqual(original.starts_at, time(11))
        self.assertEqual(original.roster.get().mark, 'present')
        self.assertEqual(LessonSession.objects.filter(schedule=schedule, status='cancelled').count(), 2)

    def test_schedule_collision_rolls_back_all_dates(self):
        self.create(local_date=self.today + timedelta(days=7), starts_at=time(11), ends_at=time(12))
        with self.assertRaises(ValidationError):
            lessons.create_schedule(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
                weekday=self.today.weekday(), start_date=self.today, end_date=self.today + timedelta(days=14),
                starts_at=time(11), ends_at=time(12))
        self.assertEqual(LessonSchedule.objects.count(), 0)
        self.assertEqual(LessonSession.objects.filter(local_date=self.today, starts_at=time(11)).count(), 0)

    def test_multi_weekday_schedule_inclusive_and_atomic(self):
        days = [0, 2, 4]
        kwargs = dict(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
            start_date=self.today, end_date=self.today + timedelta(days=13),
            starts_at=time(11), ends_at=time(12))
        schedules = lessons.create_schedules(weekdays=days + [0], **kwargs)
        sessions = LessonSession.objects.filter(schedule__in=schedules)
        self.assertEqual(len(schedules), 3)
        self.assertEqual(sessions.count(), 6)
        self.assertEqual(SessionRoster.objects.filter(session__in=sessions).count(), 6)
        self.assertTrue(all(s.local_date.weekday() in days for s in sessions))
        self.assertTrue(all(self.today <= s.local_date <= kwargs['end_date'] for s in sessions))

    def test_multi_weekday_conflict_rolls_back_earlier_days(self):
        end = self.today + timedelta(days=13)
        blocked = self.today + timedelta(days=(4 - self.today.weekday()) % 7)
        self.create(local_date=blocked, starts_at=time(11), ends_at=time(12))
        before = (LessonSession.objects.count(), AuditEvent.objects.count())
        with self.assertRaises(ValidationError):
            lessons.create_schedules(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
                weekdays=[0, 2, 4], start_date=self.today, end_date=end,
                starts_at=time(11), ends_at=time(12))
        self.assertEqual(LessonSchedule.objects.count(), 0)
        self.assertEqual((LessonSession.objects.count(), AuditEvent.objects.count()), before)

    def test_multi_weekday_form_and_missing_selection(self):
        from .lesson_views import ScheduleForm
        data = dict(group_id=self.group.pk, room_id=self.room.pk, weekdays=['0', '2', '4'],
            start_date=self.today, end_date=self.today + timedelta(days=13), starts_at='11:00', ends_at='12:00')
        form = ScheduleForm(data)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['weekdays'], [0, 2, 4])
        del data['weekdays']
        self.assertFalse(ScheduleForm(data).is_valid())
        for days in [[], [7], ['0']]:
            with self.assertRaises(ValidationError):
                lessons.create_schedules(actor=self.admin, weekdays=days)

    def test_summary_unmarked_and_cancelled(self):
        self.assertEqual(lessons.attendance_summary(self.session)['unmarked'], 1)
        self.mark(marks={str(self.student.pk): 'absent'})
        self.assertEqual(lessons.attendance_summary(self.session)['percent'], 0)
        self.session.status = 'cancelled'
        self.assertIsNone(lessons.attendance_summary(self.session)['percent'])

    def test_views_private_projection_and_post(self):
        self.login_as(self.teacher)
        url = reverse('academics:lesson-detail', args=[self.session.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        for private in ['PRIVATE-PHONE', 'PRIVATE-PARENT', 'PRIVATE-NOTES', '647301', '681301']:
            self.assertNotContains(response, private)
        self.assertEqual(self.client.post(url, {'expected_version': 1, str(self.student.pk): 'present'}).status_code, 302)
        self.assertEqual(self.client.post(url, {'expected_version': 1, str(self.student.pk): 'absent'}).status_code, 409)
        for legacy in ['late', 'excused', 'unmarked']:
            self.assertEqual(self.client.post(url, {'expected_version': 2, str(self.student.pk): legacy}).status_code, 400)
        self.assertEqual(self.client.get(reverse('academics:lesson-create')).status_code, 403)
        self.login_as(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_legacy_marks_are_displayed_and_counted_without_overwriting_history(self):
        self.login_as(self.teacher)
        detail = reverse('academics:lesson-detail', args=[self.session.pk])
        journal = reverse('academics:teaching-group', args=[self.group.pk])
        roster = self.session.roster.get(student=self.student)
        for old, current, percent in [('late', 'present', 100), ('excused', 'absent', 0)]:
            roster.mark = old
            roster.save(update_fields=['mark'])
            field = self.client.get(detail).context['form'].fields[str(self.student.pk)]
            self.assertEqual(field.initial, current)
            self.assertEqual([value for value, _ in field.choices], ['present', 'absent'])
            days = self.client.get(journal).context['rows'][0]['cells']
            cell = next(day['lessons'][0] for day in days if day['date'] == self.today)
            self.assertEqual(cell['mark'], current)
            self.assertEqual(lessons.attendance_summary(self.session)['percent'], percent)
            self.session.refresh_from_db()
            self.mark(expected_version=self.session.version, marks={str(self.student.pk): current})
            roster.refresh_from_db()
            self.assertEqual(roster.mark, old)


class ParallelLessonsTests(DataMixin, TransactionTestCase):
    def setUp(self):
        self.setUpTestData()

    def test_parallel_empty_slot_allows_only_one(self):
        from accounts.models import User
        room = Room.objects.create(name='Parallel', capacity=4)
        barrier = Barrier(2)

        def create(actor_id):
            close_old_connections()
            try:
                actor = User.objects.get(pk=actor_id)
                barrier.wait(timeout=10)
                lessons.create_session(actor=actor, group_id=self.group.pk, room_id=room.pk,
                    local_date=self.today, starts_at=time(9), ends_at=time(10))
                return 'saved'
            except ValidationError:
                return 'blocked'
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(create, [self.owner.pk, self.admin.pk]))
        self.assertCountEqual(results, ['saved', 'blocked'])
        self.assertEqual(LessonSession.objects.count(), 1)
