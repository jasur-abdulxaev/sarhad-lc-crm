"""Synthetic fixtures for the isolated O02 training project."""

import json
import re
import sys
import uuid
from datetime import time, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, LessonSession, Room, Student, TeachingAssignment
from billing import invoicing
from billing.services import freeze_enrollment, receive_payment
from reporting import payroll


def create_account(name, role, passwords):
    return User.objects.create_user(username=name, first_name=name, role=role, password=passwords[name],
                                    must_change_password=False)


@transaction.atomic
def seed(passwords):
    today = tashkent_today()
    month = today.replace(day=1)
    create_account('training-owner', User.Role.SUPERADMIN, passwords)
    admin = create_account('training-admin', User.Role.ADMIN, passwords)
    teachers = [create_account(f'training-teacher-{i}', User.Role.TEACHER, passwords) for i in range(1, 5)]
    courses = [Course.objects.create(name=f'Sun’iy kurs {i}', monthly_price=500000) for i in range(1, 4)]
    rooms = [Room.objects.create(name=f'Sun’iy xona {i}', capacity=20) for i in range(1, 5)]
    groups = [Group.objects.create(name=f'Sun’iy guruh {i + 1}', course=courses[i % 3],
                                   capacity=20, start_date=month, monthly_price=500000,
                                   planned_weekdays=[today.weekday()], status=Group.Status.ACTIVE)
              for i in range(6)]
    for index, group in enumerate(groups):
        TeachingAssignment.objects.create(group=group, teacher=teachers[index % 4], start_date=month)
    enrollments = []
    for index in range(40):
        student = Student.objects.create(internal_code=f'O02-DEMO-{index + 1:02}', full_name=f'Sun’iy o‘quvchi {index + 1}',
            parent_contact='+998000000000', parent_contact_name='Sun’iy Vasiy',
            status=Student.Status.ARCHIVED if index == 39 else Student.Status.ACTIVE)
        if index != 39:
            enrollments.append(Enrollment.objects.create(group=groups[index % 6], student=student, join_date=month))

    payroll.create_agreement(actor=admin, teacher_id=teachers[0].pk, percentage=Decimal(30),
        start_date=month, end_date=None, reason='Sun’iy kelishuv', key=uuid.uuid4())
    debt = enrollments[0]
    LessonSession.objects.create(group=debt.group, teacher=teachers[0], room=rooms[0],
                                 local_date=today, starts_at=time(8), ends_at=time(9))
    preview = invoicing.preview(actor=admin, enrollment_id=debt.pk, month=month)
    invoice = invoicing.issue_invoice(actor=admin, enrollment_id=debt.pk, month=month,
                                      fingerprint=preview['fingerprint'], key=uuid.uuid4())
    receive_payment(actor=admin, student_id=debt.student_id, invoice_id=invoice.pk, amount=200000,
                    method='cash', received_at=timezone.now(), key=uuid.uuid4(), reference='Sun’iy qisman to‘lov')
    receive_payment(actor=admin, student_id=enrollments[1].student_id, amount=100000,
                    method='cash', received_at=timezone.now(), key=uuid.uuid4(), reference='Sun’iy avans')
    freeze_enrollment(actor=admin, enrollment_id=enrollments[2].pk, start_date=today,
                      end_date=today + timedelta(days=1), reason='Sun’iy muzlatish', key=uuid.uuid4())
    payroll.sync_payroll(actor=admin)


class Command(BaseCommand):
    help = 'Yangi ajratilgan training bazasiga O02 uchun sun’iy fixture yaratadi.'

    def handle(self, *args, **options):
        database = settings.DATABASES['default']
        name = database['NAME']
        if (settings.RUNTIME_ENVIRONMENT != 'training' or database['HOST'] != 'db'
                or database['USER'] != 'sarhad_training' or not re.fullmatch(r'sarhad_training_[0-9a-f]{12}', name)):
            raise CommandError('Ajratilgan O02 training bazasi talab qilinadi.')
        if any(model.objects.exists() for model in (User, Course, Room, Group, Student)):
            raise CommandError('Fixture uchun bo‘sh training bazasi talab qilinadi.')
        try:
            passwords = json.load(sys.stdin)
        except ValueError:
            raise CommandError('Training passwords must be supplied over stdin.') from None
        required = {'training-owner', 'training-admin', *(f'training-teacher-{i}' for i in range(1, 5))}
        if (not isinstance(passwords, dict) or set(passwords) != required
                or any(not isinstance(value, str) or len(value) < 24 for value in passwords.values())):
            raise CommandError('Training passwords must be supplied over stdin.')
        seed(passwords)
        self.stdout.write('O02 synthetic fixture ready.')
