import asyncio
import json
import tempfile
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import skipIf
from unittest.mock import AsyncMock, patch

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, connection, transaction
from django.test import SimpleTestCase, TestCase, override_settings

from accounts.models import User
from academics.models import Course, Enrollment, Group, Student
from academics.services import next_student_code
from cloudflare import backup, first_run, nightly
from cloudflare.backends.common import prepare
from cloudflare.backup import parts
from cloudflare.images import is_photo
from cloudflare.transfer import load


class PrepareTests(SimpleTestCase):
    def test_backup_parts_stay_small_and_lose_nothing(self):
        rows = [json.dumps({'n': number, 'text': 'o‘' * 20}, ensure_ascii=False) for number in range(50)]
        texts = list(parts(rows, limit=500))
        self.assertTrue(all(len(text.encode()) <= 502 for text in texts))
        self.assertEqual([row for text in texts for row in json.loads(text)], [json.loads(row) for row in rows])

    def test_long_lists_become_one_parameter_and_percent_survives(self):
        sql, params = prepare("SELECT '%%' WHERE x IN (" + ', '.join(['%s'] * 150) + ')', ["a'b"] + list(range(149)))
        self.assertEqual(len(params), 1)
        self.assertIn("SELECT '%'", sql)
        self.assertNotIn("a'b", sql)

    def test_photo_signature(self):
        self.assertTrue(is_photo(b'\xff\xd8\xff\xe0'))
        self.assertFalse(is_photo(b'<svg xmlns='))


class NightlyTests(SimpleTestCase):
    """Who hears about a copy that was not made (D98)."""
    def morning(self, done, copy_error=None):
        is_done = AsyncMock(side_effect=done if isinstance(done, Exception) else None, return_value=done)
        copy, tell = AsyncMock(side_effect=copy_error), AsyncMock()
        try:
            asyncio.run(nightly.second_chance(is_done, copy, tell))
        except OSError:
            pass
        return copy.await_count, [call.args[0] for call in tell.await_args_list]

    def test_a_failed_copy_is_told_and_still_raises(self):
        tell = AsyncMock()
        with self.assertRaises(OSError):
            asyncio.run(nightly.guarded(AsyncMock(side_effect=OSError), tell))
        tell.assert_awaited_once_with(nightly.FAILED)
        tell = AsyncMock()
        asyncio.run(nightly.guarded(AsyncMock(), tell))
        tell.assert_not_awaited()

    def test_the_morning_check_repeats_a_missing_copy(self):
        self.assertEqual(self.morning(True), (0, []))
        self.assertEqual(self.morning(False), (1, [nightly.LATE]))
        self.assertEqual(self.morning(OSError()), (1, [nightly.LATE]))
        self.assertEqual(self.morning(False, OSError()), (1, [nightly.FAILED]))


@skipIf(connection.vendor == 'postgresql', 'SQLite rules')
class SQLiteRulesTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(name='Tarix')
        self.group = Group.objects.create(name='A', course=self.course, capacity=5, start_date=date(2026, 9, 1))
        self.student = Student.objects.create(full_name='Laylo', internal_code='SLC-00007')

    def enroll(self, start, end=None):
        return Enrollment.objects.create(group=self.group, student=self.student, join_date=start, leave_date=end)

    def test_dates_may_touch_but_not_overlap(self):
        first = self.enroll(date(2026, 9, 1), date(2026, 9, 30))
        second = self.enroll(date(2026, 10, 1))
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.enroll(date(2026, 12, 1))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Enrollment.objects.filter(pk=first.pk).update(leave_date=second.join_date)
        self.assertEqual(Enrollment.objects.filter(pk=first.pk).update(leave_date=first.leave_date - timedelta(days=1)), 1)

    def test_bad_weekdays_are_refused_by_the_database(self):
        for value in ([7], [1.5], {'a': 1}, ['1'], [0] * 8):
            with self.subTest(value), self.assertRaises(IntegrityError), transaction.atomic():
                Group.objects.filter(pk=self.group.pk).update(planned_weekdays=value)

    def test_next_code_ignores_other_formats(self):
        Student.objects.create(full_name='B', internal_code='SLC-99x')
        self.assertEqual(next_student_code(), 'SLC-00008')

    def test_inner_rollback_keeps_outer_work_and_long_search_works(self):
        with transaction.atomic():
            Course.objects.create(name='B')
            try:
                with transaction.atomic():
                    Course.objects.create(name='C')
                    raise ValueError
            except ValueError:
                pass
        self.assertEqual(set(Course.objects.values_list('name', flat=True)), {'Tarix', 'B'})
        self.assertFalse(Course.objects.filter(name__icontains='x' * 80).exists())

    def test_more_than_one_hundred_rows(self):
        Student.objects.bulk_create([Student(internal_code=f'N{i}', full_name=f'N {i}') for i in range(250)])
        ids = list(Student.objects.values_list('pk', flat=True))
        self.assertEqual(Student.objects.filter(pk__in=ids).count(), 251)

    def test_export_keeps_exact_times_and_load_refuses_a_used_database(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'export.json'
            call_command('export_data', str(path), verbosity=0, stdout=open(Path(folder) / 'out', 'w'))
            records = json.loads(path.read_text(encoding='utf-8'))
        saved = {record['pk']: record['fields'] for record in records}
        self.assertEqual(saved[str(self.student.pk)]['created_at'], self.student.created_at.isoformat())
        Group.objects.all().delete()
        Course.objects.all().delete()
        Student.objects.all().delete()
        self.assertEqual(load(records)['academics.group'], 1)
        self.assertEqual(Student.objects.get().created_at, self.student.created_at)
        User.objects.create(username='x', role='ADMIN')
        with self.assertRaises(ValueError):
            load(records)

    def test_null_allocation_is_still_unique(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT sql FROM sqlite_master WHERE name = 'sarhad_guard_payroll_unique_line'")
            self.assertIn('ifnull("allocation_id"', cursor.fetchone()[0])


OWNER = '0b8f1c1e-7a53-4a39-9d8e-2f6c1b7f5a10'


@override_settings(OWNER_MFA_KEYS={OWNER: 'A' * 32})
class FirstRunTests(TestCase):
    def test_owner_is_made_once_with_the_id_of_the_phone_code(self):
        self.assertRaises(ValidationError, first_run.first_owner, 'ega', '12345678')
        self.assertTrue(first_run.first_owner('ega', 'Sinov-uchun-parol-1'))
        owner = User.objects.get()
        self.assertEqual((str(owner.pk), owner.role, owner.must_change_password), (OWNER, 'SUPERADMIN', True))
        self.assertTrue(owner.check_password('Sinov-uchun-parol-1'))
        self.assertFalse(first_run.first_owner('boshqa', 'Sinov-uchun-parol-2'))
        self.assertEqual(User.objects.count(), 1)

    def test_the_first_administrator_comes_with_the_owner(self):
        first_run.first_owner('ega', 'Sinov-uchun-parol-1', 'Sinov-uchun-parol-3')
        admin = User.objects.get(role='ADMIN')
        self.assertEqual((admin.username, admin.must_change_password), ('admin', True))
        self.assertTrue(admin.check_password('Sinov-uchun-parol-3'))

    @override_settings(OWNER_MFA_KEYS={})
    def test_no_owner_without_a_phone_code(self):
        self.assertRaises(ValueError, first_run.first_owner, 'ega', 'Sinov-uchun-parol-1')


@skipIf(connection.vendor == 'postgresql', 'Runs only inside the Durable Object')
class RestoreTests(TestCase):
    def prepare(self, env):
        # Nothing here really waits, so no event loop: a loop would open a second connection outside the test's transaction.
        with self.assertRaises(StopIteration):
            first_run.prepare(env).send(None)

    def test_copy_goes_only_into_an_empty_database(self):
        User.objects.create(username='ega', role='SUPERADMIN')
        records = [json.loads(row) for row in backup.export_rows()]
        env = SimpleNamespace(SARHAD_RESTORE_DAY='2027-01-15', BACKUP=None)
        with patch.object(backup, 'read', AsyncMock(return_value=records)) as read:
            self.prepare(env)
            read.assert_not_called()
            User.objects.all().delete()
            self.prepare(env)
            read.assert_awaited_once_with(None, date(2027, 1, 15))
        self.assertEqual(User.objects.get().username, 'ega')
