"""Synthetic local payroll report fixture; only DEBUG demo database."""
import json
import secrets
import uuid
from datetime import time, timedelta
from pathlib import Path

from django.conf import settings
from django.utils import timezone

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, LessonSession, Room, Student, TeachingAssignment
from billing.invoicing import issue_invoice, preview
from billing.services import receive_payment
from reporting.models import SalaryAgreement

if not settings.DEBUG:
    raise RuntimeError('Faqat lokal DEBUG muhit.')
suffix = secrets.token_hex(4)
month = tashkent_today().replace(day=1)
teacher = User.objects.get(username='demo-teacher', is_active=True)
admin = User.objects.get(username='demo-admin', is_active=True)
other = User.objects.create_user(username='p6-teacher-' + suffix, first_name='P6 Teacher ' + suffix,
    role='TEACHER', must_change_password=False)
course = Course.objects.create(name='P6 course ' + suffix, monthly_price=600000)
group = Group.objects.create(name='P6 group ' + suffix, course=course, capacity=8,
    start_date=month, monthly_price=600000, status='active')
room = Room.objects.create(name='P6 room ' + suffix, capacity=8)
student = Student.objects.create(full_name='P6 Student ' + suffix, internal_code='P6' + suffix)
enrollment = Enrollment.objects.create(group=group, student=student, join_date=month)
TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=month, end_date=month + timedelta(days=5))
TeachingAssignment.objects.create(group=group, teacher=other, start_date=month + timedelta(days=6))
for offset in range(12):
    LessonSession.objects.create(group=group, teacher=teacher if offset < 6 else other, room=room,
        local_date=month + timedelta(days=offset), starts_at=time(23), ends_at=time(23, 30))
calculation = preview(actor=admin, enrollment_id=enrollment.pk, month=month)
invoice = issue_invoice(actor=admin, enrollment_id=enrollment.pk, month=month,
    fingerprint=calculation['fingerprint'], key=uuid.uuid4())
receive_payment(actor=admin, student_id=student.pk, amount=200000, method='cash', received_at=timezone.now(),
    key=uuid.uuid4(), invoice_id=invoice.pk, reference='Synthetic P6 receipt')
Path('.local/p6-demo.json').write_text(json.dumps({'month': str(month), 'teacher': str(teacher.pk),
    'other': str(other.pk), 'other_name': other.first_name, 'student': str(student.pk), 'suffix': suffix,
    'needs_teacher_agreement': not SalaryAgreement.objects.filter(teacher=teacher).exists()}), encoding='utf-8')
print('P6 synthetic 12 lessons / 2 teachers / 200000 receipt ready.')
