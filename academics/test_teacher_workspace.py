import uuid
from unittest.mock import patch
from datetime import datetime, time, timedelta, timezone as dt_timezone
from django.test import TestCase, override_settings
from django.urls import reverse
from gamification.models import CoinEntry
from . import lessons
from .models import AuditEvent, Enrollment, Room, SessionRoster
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
            key=str(uuid.uuid4()))

    def test_coin_inline_without_lesson_and_idempotent(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Bugun faol dars yo‘q')  # owner 2026-12-20: hints removed
        self.assertContains(response, '<span>Coin (+ / −)</span>', html=True)
        self.assertNotContains(response, 'register-deduct')
        data = self.coin_data()
        for _ in range(2):
            self.assertEqual(self.client.post(self.url, data).status_code, 302)
        self.assertEqual(CoinEntry.objects.filter(kind='earn').count(), 1)
        self.assertEqual(CoinEntry.objects.get(kind='earn').reason, '')
        self.assertNotContains(self.client.get(self.url), 'name="reason"')
        response = self.client.get(self.url)
        self.assertEqual(response.context['rows'][0]['coin']['coin_balance'], 5)
        self.assertEqual(response.context['rows'][0]['today_coin'], 5)
        # One box adds and takes away: -3 is a deduction with a fixed reason, 0 and overdrafts are refused.
        self.assertEqual(self.client.post(self.url, {**self.coin_data(), 'amount': 0}).status_code, 400)
        refused = self.client.post(self.url, {**self.coin_data(), 'amount': -6})
        self.assertContains(refused, 'Mumkin emas: o‘quvchida 5 coin bor, 6 coin ayirib bo‘lmaydi.', status_code=400)
        self.assertNotContains(refused, '__all__', status_code=400)
        self.assertEqual(self.client.get(self.url).context['rows'][0]['coin']['coin_balance'], 5)
        self.assertEqual(self.client.post(self.url, {**self.coin_data(), 'amount': -3}).status_code, 302)
        deduction = CoinEntry.objects.get(kind='deduction')
        self.assertEqual((deduction.amount, deduction.reason), (-3, 'Jurnal orqali ayirildi'))
        self.assertEqual(self.client.get(self.url).context['rows'][0]['coin']['coin_balance'], 2)
        # Today's change is signed: +5 then −3 shows +2; a further −2 net goes negative and red.
        self.assertEqual(self.client.get(self.url).context['rows'][0]['today_coin'], 2)
        # Coins given by the admin are not the teacher's own change; the teacher then takes 4 away.
        from gamification import services as coin_services
        coin_services.award(actor=self.admin, group_id=self.group.pk, student_id=self.student.pk, amount=10, key=str(uuid.uuid4()))
        self.assertEqual(self.client.post(self.url, {**self.coin_data(), 'amount': -4}).status_code, 302)
        response = self.client.get(self.url)
        self.assertEqual(response.context['rows'][0]['today_coin'], -2)
        self.assertContains(response, 'register-earned is-minus')
        self.assertContains(response, '<span>−2</span>', html=True)

    def test_inline_attendance_and_stale_version(self):
        lesson = self.create_lesson()
        response = self.client.get(self.url)
        self.assertContains(response, 'class="register-mark"')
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
        # Side panel: group facts and student contacts, no tariff; the old group switcher row is gone.
        self.assertIn('group-aside', body)
        self.assertNotIn('aria-label="Mening guruhlarim"', body)
        grades = self.client.get(reverse('academics:group-learning', args=[self.group.pk, 'grades'])).content.decode()
        self.assertIn('group-aside', grades)
        self.assertIn('Guardian Test', grades)
        self.assertEqual(CoinEntry.objects.count(), 0)
        self.login_as(self.admin)
        self.assertEqual(self.client.post(self.url, self.coin_data()).status_code, 403)

    def test_single_cell_save_replay_dates_and_scope(self):
        lesson = self.create_lesson()
        data = dict(action='mark', lesson_id=str(lesson.pk), student_id=str(self.student.pk),
                    expected_version=1, mark='present')
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        self.assertEqual(SessionRoster.objects.get(session=lesson).mark, 'present')
        self.assertEqual(self.client.post(self.url, data).status_code, 409)
        data.update(expected_version=2, student_id=str(self.foreign.pk))
        self.assertEqual(self.client.post(self.url, data).status_code, 400)
        for delta in [-1, 1]:
            day = self.today + timedelta(days=delta)
            with patch('academics.lessons.tashkent_today', return_value=day):
                other = self.create_lesson(day)
            data.update(lesson_id=str(other.pk), student_id=str(self.student.pk), expected_version=1)
            self.assertEqual(self.client.post(self.url, data).status_code, 400)
            self.assertEqual(SessionRoster.objects.get(session=other).mark, 'unmarked')

    def test_single_cell_clear_is_same_day_and_audited(self):
        lesson = self.create_lesson()
        row = lesson.roster.get(student=self.student)
        data = dict(action='mark', lesson_id=str(lesson.pk), student_id=str(self.student.pk), expected_version=1, mark='absent')
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        marked = self.client.get(self.url)
        self.assertContains(marked, 'register-mark-clear')
        self.assertNotContains(marked, 'class="register-mark-options"')
        data.update(expected_version=2, mark='unmarked')
        tomorrow = self.today + timedelta(days=1)
        with patch('academics.lessons.tashkent_today', return_value=tomorrow):
            self.assertEqual(self.client.post(self.url, data).status_code, 400)
            self.assertNotContains(self.client.get(self.url), 'register-mark-clear')
        row.refresh_from_db()
        self.assertEqual(row.mark, 'absent')
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        row.refresh_from_db()
        self.assertEqual(row.mark, 'unmarked')
        latest = AuditEvent.objects.filter(action='attendance.saved', entity_id=lesson.pk).first()
        self.assertEqual(latest.changes['before'][str(self.student.pk)], 'absent')
        self.assertEqual(latest.changes['after'][str(self.student.pk)], 'unmarked')
        self.assertContains(self.client.get(self.url), 'class="register-mark-options"')

    def test_midnight_rejects_open_cell_but_coin_remains_available(self):
        lesson = self.create_lesson()
        before_midnight = datetime.combine(self.today, time(18, 59, 59), dt_timezone.utc)
        data = dict(action='mark', lesson_id=str(lesson.pk), student_id=str(self.student.pk),
                    expected_version=1, mark='present')
        with patch('academics.lessons.timezone.now', return_value=before_midnight):
            # The simulated end of day can exceed the real login's session TTL.
            self.login_as(self.teacher)
            self.assertRedirects(self.client.post(self.url, data), self.url, fetch_redirect_response=False)
        events_before = AuditEvent.objects.filter(action='attendance.saved', entity_id=lesson.pk).count()
        self.assertEqual(events_before, 1)
        after_midnight = before_midnight + timedelta(seconds=1)
        for mark in ('absent', 'unmarked'):
            with self.subTest(mark=mark), patch('academics.lessons.timezone.now', return_value=after_midnight):
                response = self.client.post(self.url, dict(data, expected_version=2, mark=mark,
                    local_date=str(self.today), timezone='UTC', date=str(self.today)))
            self.assertEqual(response.status_code, 400)
            lesson.refresh_from_db()
            self.assertEqual(lesson.version, 2)
            self.assertEqual(lesson.roster.get(student=self.student).mark, 'present')
        self.assertEqual(AuditEvent.objects.filter(action='attendance.saved', entity_id=lesson.pk).count(), events_before)
        with patch('academics.lessons.timezone.now', return_value=after_midnight):
            self.assertRedirects(self.client.post(self.url, self.coin_data()),
                                 f'{self.url}#student-{self.student.pk}', fetch_redirect_response=False)
        self.assertEqual(CoinEntry.objects.filter(kind='earn', wallet__student=self.student).count(), 1)

    def test_month_register_history_and_plain_contact(self):
        self.create_lesson()
        response = self.client.get(self.url)
        self.assertContains(response, 'Guardian Test')
        self.assertContains(response, '+999000000001')
        self.assertNotContains(response, 'parent-contact')
        self.assertEqual(len(response.context['month_lessons']), 1)
        self.assertTrue(response.context['rows'][0]['cells'][0]['lessons'][0]['editable'])
        self.assertNotContains(response, 'Yaqin darslar')
        response = self.client.get(self.url, {'month': '2020-01'})
        self.assertEqual(len(response.context['month_lessons']), 0)
        self.assertNotContains(response, 'data-register-date=')
        self.assertEqual(len(response.context['rows']), 1)
        self.assertContains(response, '<button type="submit" aria-label="Coinni saqlash">Coin</button>', html=True)
        self.assertEqual(self.client.get(self.url, {'month': 'bad'}).status_code, 200)

    def test_dashboard_journal_and_group_ranking_links(self):
        self.assertNotContains(self.client.get(self.url), 'data-register-jump')
        lesson = self.create_lesson()
        dashboard = self.client.get(reverse('dashboard'))
        self.assertContains(dashboard, f'href="{self.url}#today"')
        self.assertContains(dashboard, f'href="{self.url}" class="nav-link nav-group-link"')
        foreign_group_url = reverse('academics:teaching-group', args=[self.foreign_group.pk])
        self.assertNotContains(dashboard, foreign_group_url)
        self.assertContains(dashboard, reverse('academics:lesson-detail', args=[lesson.pk]))
        # Teacher rail: logo opens the profile, only own groups are listed; profile selects a group roster.
        self.assertContains(dashboard, f'class="rail-brand" href="{reverse("profile")}"')
        self.assertContains(dashboard, f'href="{self.url}" class="rail-link"')
        profile = self.client.get(reverse('profile'), {'group': self.group.pk})
        self.assertEqual(profile.context['selected']['id'], self.group.pk)
        self.assertContains(profile, 'Guruhga o‘tish')
        response = self.client.get(self.url)
        self.assertContains(response, 'Bugungi darsga')
        self.assertEqual(response.context['initial_day'], self.today)
        self.assertNotContains(self.client.get(self.url, {'month': '2020-01'}), 'data-register-jump')
        ranking_url = reverse('coins:group', args=[self.group.pk])
        self.assertContains(response, f'href="{ranking_url}#monthly-ranking"')
        self.assertContains(self.client.get(ranking_url), 'id="monthly-ranking"')
        foreign_ranking_url = reverse('coins:group', args=[self.foreign_group.pk])
        self.assertEqual(self.client.get(foreign_ranking_url).status_code, 404)

    def test_month_shows_only_lesson_days_and_keeps_historical_rosters(self):
        start = self.today - timedelta(days=7)
        weekdays = [1, 3, 5]
        with patch('academics.lessons.tashkent_today', return_value=start):
            lessons.create_schedules(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
                weekdays=weekdays, start_date=start, end_date=self.today + timedelta(days=7),
                starts_at=time(10), ends_at=time(11))
        historical = lessons.visible_sessions(self.teacher).filter(
            group=self.group, local_date__lt=self.today, local_date__month=self.today.month).first()
        if historical:
            historical.roster.filter(student=self.student).update(mark='present')
        Enrollment.objects.filter(student=self.student, group=self.group).update(
            leave_date=self.today - timedelta(days=1))
        response = self.client.get(self.url)
        expected = [start + timedelta(days=offset) for offset in range(15)
                    if (start + timedelta(days=offset)).month == self.today.month
                    and (start + timedelta(days=offset)).weekday() in weekdays]
        self.assertEqual([lesson['local_date'] for lesson in response.context['month_lessons']], expected)
        days = list(response.context['month_days'])
        self.assertEqual([day['date'] for day in days], expected)
        self.assertContains(response, 'data-register-date=', count=len(expected))
        row = response.context['rows'][0]
        self.assertEqual(row['id'], str(self.student.pk))
        self.assertIsNone(row.get('contact'))
        self.assertIsNone(row.get('coin'))
        self.assertNotContains(response, '+999000000001')
        self.assertEqual([cell['editable'] for day in row['cells'] for cell in day['lessons']],
                         [day == self.today for day in expected])
        if historical:
            past = next(day['lessons'][0] for day in row['cells'] if day['date'] == historical.local_date)
            self.assertEqual((past['label'], past['editable']), ('Keldi', False))

    def test_multiple_lessons_share_one_date_column(self):
        first = self.create_lesson()
        second = lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=self.room.pk,
            local_date=self.today, starts_at=time(12), ends_at=time(13))
        response = self.client.get(self.url)
        cells = response.context['rows'][0]['cells'][0]['lessons']
        self.assertEqual([cell['lesson']['id'] for cell in cells], [first.pk, second.pk])
        self.assertContains(response, f'data-register-date="{self.today}"', count=1)

    def test_current_month_opens_at_next_or_last_lesson_without_cancelled_dates(self):
        first = self.today.replace(day=1)
        cancelled_day = first.replace(day=2)
        next_day = first.replace(day=4)
        with patch('academics.lessons.tashkent_today', return_value=first):
            self.create_lesson(first)
            cancelled = self.create_lesson(cancelled_day)
            lessons.cancel_session(actor=self.admin, session_id=cancelled.pk, expected_version=1,
                                   reason='Schedule change')
            self.create_lesson(next_day)
        with patch('academics.lessons.tashkent_today', return_value=cancelled_day):
            response = self.client.get(self.url)
            self.assertEqual(response.context['initial_day'], next_day)
            self.assertContains(response, 'Navbatdagi darsga')
            self.assertNotContains(response, f'data-register-date="{cancelled_day}"')
        with patch('academics.lessons.tashkent_today', return_value=first.replace(day=5)):
            response = self.client.get(self.url)
            self.assertEqual(response.context['initial_day'], next_day)
            self.assertContains(response, 'Oxirgi darsga')


@override_settings(SECURE_SSL_REDIRECT=False)
class ManagementWorkspaceTests(DataMixin, TestCase):
    def setUp(self):
        self.url = reverse('academics:detail', args=['groups', self.group.pk])
        self.room = Room.objects.create(name='Admin room', capacity=4)
        self.lesson = lessons.create_session(actor=self.admin, group_id=self.group.pk,
            room_id=self.room.pk, local_date=self.today, starts_at=time(12), ends_at=time(13))

    def test_both_management_roles_attendance_reason_and_coin_replay(self):
        for actor in [self.admin, self.owner]:
            with self.subTest(role=actor.role):
                self.login_as(actor)
                response = self.client.get(self.url)
                # D40 (2026-12-21): only the admin page shows the daily controls; the owner keeps the server right.
                check = self.assertContains if actor == self.admin else self.assertNotContains
                check(response, 'Davomatni saqlash sababi')
                check(response, 'O‘quvchilarni boshqarish')
                check(response, 'Coinni tuzatish')
                self.lesson.refresh_from_db()
                data = dict(action='attendance', lesson_id=str(self.lesson.pk),
                    expected_version=self.lesson.version, **{str(self.student.pk): 'absent'})
                self.assertEqual(self.client.post(self.url, data).status_code, 400)
                data['reason'] = 'Admin tekshiruv'
                self.assertEqual(self.client.post(self.url, data).status_code, 302)
                self.assertEqual(SessionRoster.objects.get(session=self.lesson).mark, 'absent')
                coin = dict(action='coin', student_id=str(self.student.pk), amount=4,
                    reason='Ragbat', key=str(uuid.uuid4()))
                self.assertEqual(self.client.post(self.url, coin).status_code, 302)
                self.assertEqual(self.client.post(self.url, coin).status_code, 302)
        self.assertEqual(CoinEntry.objects.filter(kind='earn').count(), 2)
        from .models import AuditEvent
        self.assertEqual(AuditEvent.objects.filter(action='attendance.saved', reason='Admin tekshiruv').count(), 2)

    def test_group_scope_inactive_coin_and_teacher_deny(self):
        self.login_as(self.admin)
        coin = dict(action='coin', student_id=str(self.foreign.pk), amount=4,
            reason='Wrong group', key=str(uuid.uuid4()))
        self.assertEqual(self.client.post(self.url, coin).status_code, 400)
        foreign = lessons.create_session(actor=self.admin, group_id=self.foreign_group.pk,
            room_id=self.room.pk, local_date=self.today, starts_at=time(14), ends_at=time(15))
        self.assertEqual(self.client.post(self.url, dict(action='attendance', lesson_id=str(foreign.pk),
            expected_version=1, reason='Wrong group', **{str(self.foreign.pk): 'present'})).status_code, 400)
        self.group.status = 'archived'
        self.group.save()
        self.assertEqual(self.client.get(self.url).status_code, 200)
        coin['student_id'] = str(self.student.pk)
        self.assertEqual(self.client.post(self.url, coin).status_code, 400)
        self.assertEqual(CoinEntry.objects.count(), 0)
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, coin).status_code, 403)

    def test_past_correction_stays_on_existing_audited_lesson_form(self):
        self.login_as(self.admin)
        from .models import LessonSession
        LessonSession.objects.filter(pk=self.lesson.pk).update(local_date=self.today - timedelta(days=1))
        response = self.client.get(self.url)
        self.assertNotContains(response, 'id="attendance-form"')
        url = reverse('academics:lesson-detail', args=[self.lesson.pk])
        self.assertEqual(self.client.post(url, dict(expected_version=1, reason='Old attendance correction',
            **{str(self.student.pk): 'present'})).status_code, 302)
        self.assertEqual(SessionRoster.objects.get(session=self.lesson).mark, 'present')
