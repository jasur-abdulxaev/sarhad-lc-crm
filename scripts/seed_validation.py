"""Synthetic-only validation fixture. Training starts with owner/admin only."""
import json
import os
import secrets
from datetime import time, timedelta
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, LessonSession, Room, SessionRoster, Student, TeachingAssignment
from billing.models import Allocation, Invoice, Payment
from gamification.models import CoinEntry, CoinWallet
from reporting.models import SalaryAgreement

kind = os.environ.get('SARHAD_ISOLATED_DB_KIND')
if kind not in ('training', 'bench') or '_' + kind + '_' not in settings.DATABASES['default']['NAME'] or User.objects.exists():
    raise RuntimeError('Fresh isolated validation database required.')
credentials = {'database': settings.DATABASES['default']['NAME'], 'accounts': {}}


def account(name, role):
    password = secrets.token_urlsafe(24)
    user = User.objects.create_user(username=name, first_name=name, role=role, password=password, must_change_password=False)
    credentials['accounts'][name] = {'password': password, 'id': str(user.pk)}
    return user


with transaction.atomic():
    owner = account(kind + '-owner', 'SUPERADMIN')
    account(kind + '-admin', 'ADMIN')
    if kind == 'bench':
        month = tashkent_today().replace(day=1)
        teachers = [account(f'bench-teacher-{index:02}', 'TEACHER') for index in range(20)]
        SalaryAgreement.objects.bulk_create([SalaryAgreement(teacher=teacher, percentage=Decimal(30), start_date=month,
            actor=owner, reason='Synthetic benchmark agreement') for teacher in teachers])
        course = Course.objects.create(name='Synthetic benchmark course', monthly_price=500000)
        rooms = [Room.objects.create(name=f'Benchmark room {index}', capacity=25) for index in range(10)]
        credentials['groups'] = []
        for index in range(50):
            teacher = teachers[index % 20]
            group = Group.objects.create(name=f'Benchmark group {index:02}', course=course, capacity=25,
                start_date=month, monthly_price=500000, status='active')
            TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=month)
            students = [Student.objects.create(internal_code=f'BENCH{index:02}{item:02}',
                full_name=f'Synthetic Student {index:02}-{item:02}') for item in range(20)]
            enrollments = Enrollment.objects.bulk_create([Enrollment(group=group, student=student, join_date=month) for student in students])
            lessons = LessonSession.objects.bulk_create([LessonSession(group=group, teacher=teacher,
                room=rooms[index % 10], local_date=month + timedelta(days=day),
                starts_at=time(9 + index // 10 * 2), ends_at=time(10 + index // 10 * 2)) for day in range(12)])
            SessionRoster.objects.bulk_create([SessionRoster(session=lesson, student=student) for lesson in lessons for student in students])
            for student, enrollment in zip(students, enrollments):
                calculation = {'version': 'synthetic-bench', 'eligible_ids': [str(lesson.pk) for lesson in lessons],
                    'eligible_lessons': 12, 'total_lessons': 12}
                invoice = Invoice.objects.create(enrollment=enrollment, billing_month=month, gross=500000,
                    discount=0, net=500000, calculation=calculation, actor=owner)
                payment = Payment.objects.create(student=student, amount=200000, method='cash',
                    received_at=timezone.now(), actor=owner, reference='Synthetic benchmark')
                Allocation.objects.create(payment=payment, invoice=invoice, amount=200000, actor=owner, effective_at=payment.received_at)
                wallet = CoinWallet.objects.create(student=student, balance=100)
                CoinEntry.objects.create(wallet=wallet, amount=100, kind='earn', group=group, actor=owner, reason='Synthetic opening coins')
            credentials['groups'].append({'id': str(group.pk), 'teacher': teacher.username, 'student': str(students[0].pk)})
Path('.local/' + kind + '-credentials.json').write_text(json.dumps(credentials), encoding='utf-8')
print('Synthetic ' + kind + ' fixture ready.')
