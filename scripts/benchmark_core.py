"""Run via manage.py shell in a fresh, isolated PostgreSQL benchmark database.

Measures Django request/DB/rendering time, excluding network, TLS and login.
Creates only synthetic academic fixtures and audited coin/attendance operations.
"""
import json
import math
import os
import statistics
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time as clock_time, timedelta
from threading import Barrier
from zoneinfo import ZoneInfo

from django.apps import apps
from django.conf import settings
from django.db import close_old_connections, connection, transaction
from django.db.models import Sum
from django.test import Client, override_settings

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import (
    AuditEvent, Course, Enrollment, Group, LessonSession, Room,
    SessionRoster, Student, TeachingAssignment,
)
from gamification.models import CoinEntry, CoinRequest, CoinWallet


def require_fresh_benchmark():
    if (connection.vendor != 'postgresql' or os.environ.get('SARHAD_ISOLATED_DB_KIND') != 'bench'
            or '_bench_' not in settings.DATABASES['default']['NAME']):
        raise RuntimeError('Fresh isolated PostgreSQL benchmark database required.')
    # migrate creates these two framework catalogs even in a fresh database.
    framework_catalogs = {'auth.permission', 'contenttypes.contenttype'}
    if any(model.objects.exists() for model in apps.get_models()
           if model._meta.label_lower not in framework_catalogs):
        raise RuntimeError('Benchmark database must be empty. Existing data is never removed.')


def authenticated_client(user):
    client = Client()
    client.force_login(user)
    session = client.session
    session['account_version'] = user.session_version
    session.save()
    return client


@transaction.atomic
def seed():
    today = tashkent_today()
    first = today.replace(day=1)
    dates = sorted({today, *(first + timedelta(days=i) for i in range(0, 28, 2))})
    course = Course.objects.create(name='Synthetic core benchmark')
    teachers = []
    for i in range(8):
        teacher = User(username=f'core-bench-{i}', role='TEACHER', must_change_password=False)
        teacher.set_unusable_password()
        teacher.save()
        teachers.append(teacher)
    fixtures = []
    for i in range(16):
        teacher = teachers[i % 8]
        group = Group.objects.create(name=f'Core bench group {i}', course=course, capacity=24,
            start_date=first, status='active')
        room = Room.objects.create(name=f'Core bench room {i}', capacity=24)
        TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=first)
        students = [Student(internal_code=f'CORE-BENCH-{i}-{j}', full_name=f'Synthetic {i:02}-{j:02}',
            parent_contact='+999000000001', parent_contact_name='Synthetic Guardian') for j in range(24)]
        Student.objects.bulk_create(students)
        Enrollment.objects.bulk_create([Enrollment(group=group, student=s, join_date=first) for s in students])
        current = None
        for day in dates:
            hour = 9 if i < 8 else 11
            lesson = LessonSession.objects.create(group=group, teacher=teacher, room=room, local_date=day,
                starts_at=clock_time(hour), ends_at=clock_time(hour + 1))
            SessionRoster.objects.bulk_create([SessionRoster(session=lesson, student=s) for s in students])
            if day == today:
                current = lesson
        fixtures.append((authenticated_client(teacher), group, students[0], current))
    return fixtures


def parallel(items, action):
    barrier = Barrier(len(items))

    def run(item):
        close_old_connections()
        try:
            barrier.wait(timeout=30)
            return action(item)
        finally:
            close_old_connections()
    with ThreadPoolExecutor(max_workers=len(items)) as pool:
        return list(pool.map(run, items))


def stats(values):
    ordered = sorted(values)
    return {'samples': len(values), 'p50_ms': round(statistics.median(values), 2),
            'p95_ms': round(ordered[math.ceil(.95 * len(values)) - 1], 2),
            'max_ms': round(max(values), 2)}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def measure(item, write=False):
    client, group, student, _ = item
    path = f'/center/teaching/groups/{group.pk}/'
    warmup = client.get(path)
    require(warmup.status_code == 200, f'Journal warmup returned {warmup.status_code}')
    timings = []
    for _ in range(6):
        started = time.perf_counter()
        response = (client.post(path, dict(action='coin', student_id=str(student.pk), amount=1, key=str(uuid.uuid4())))
                    if write else client.get(path))
        require(response.status_code == (302 if write else 200), f'Request returned {response.status_code}')
        if write:
            journal = client.get(path)
            require(journal.status_code == 200, f'Journal reload returned {journal.status_code}')
        timings.append((time.perf_counter() - started) * 1000)
    return timings


def main():
    require_fresh_benchmark()
    with override_settings(ALLOWED_HOSTS=['testserver'], SECURE_SSL_REDIRECT=False, DEBUG=False):
        fixtures = seed()
        client, group, student, lesson = fixtures[0]
        url = f'/center/teaching/groups/{group.pk}/'
        second = authenticated_client(lesson.teacher)
        mark = dict(action='mark', lesson_id=str(lesson.pk), student_id=str(student.pk),
                    expected_version=1, mark='present')
        statuses = parallel([client, second], lambda c: c.post(url, mark).status_code)
        require(sorted(statuses) == [302, 409], f'Attendance race returned {statuses}')
        require(SessionRoster.objects.get(session=lesson, student=student).mark == 'present', 'Attendance mark mismatch')
        require(AuditEvent.objects.filter(action='attendance.saved', entity_id=lesson.pk).count() == 1,
                'Attendance audit count mismatch')
        data = dict(action='coin', student_id=str(student.pk), amount=1, key=str(uuid.uuid4()))
        retry_statuses = parallel([client, second], lambda c: c.post(url, data).status_code)
        require(retry_statuses == [302, 302], f'Coin retry returned {retry_statuses}')
        require(CoinEntry.objects.count() == CoinRequest.objects.count() == 1, 'Coin retry was not idempotent')
        reads = [v for batch in parallel(fixtures[:8], measure) for v in batch]
        writes = [v for batch in parallel(fixtures[:8], lambda item: measure(item, write=True)) for v in batch]
        for wallet in CoinWallet.objects.all():
            require(wallet.balance == wallet.entries.aggregate(total=Sum('amount'))['total'], 'Wallet ledger mismatch')
        count = CoinEntry.objects.count()
        require(count == CoinRequest.objects.count() == AuditEvent.objects.filter(action='coin.award').count() == 49,
                'Coin ledger/request/audit counts mismatch')
        require(tashkent_today() == lesson.local_date, 'Run crossed midnight. Repeat in a fresh benchmark DB.')
        print(json.dumps({'profile': {'students': 384, 'groups': 16, 'teachers': 8,
            'parallel_teachers': 8, 'lessons': LessonSession.objects.count()},
            'timestamp': datetime.now(ZoneInfo('Asia/Tashkent')).isoformat(),
            'runtime': 'Django HTTP test client, PostgreSQL, no network/TLS/login timing',
            'journal_get': stats(reads), 'coin_post_and_journal_get': stats(writes),
            'attendance_race': statuses, 'coin_retry': 'one ledger/request/audit',
            'reconciliation': f'{count} entries, requests and award audits match, wallet sums match'}, indent=2))


if __name__ == '__main__':
    main()
