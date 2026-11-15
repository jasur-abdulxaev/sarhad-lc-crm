"""Synthetic local P4 historical lessons; never run against a real database."""
import json
import secrets
from datetime import time, timedelta
from pathlib import Path

from django.conf import settings

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, LessonSession, Room, Student, TeachingAssignment

if not settings.DEBUG:
    raise RuntimeError('Faqat lokal DEBUG muhit.')
suffix = secrets.token_hex(4)
month = tashkent_today().replace(day=1)
teacher = User.objects.get(username='demo-teacher', is_active=True)
course = Course.objects.create(name='P4 course ' + suffix, monthly_price=500000)
group = Group.objects.create(name='P4 group ' + suffix, course=course, capacity=8,
    start_date=month, monthly_price=500000, status='active')
room = Room.objects.create(name='P4 room ' + suffix, capacity=8)
student = Student.objects.create(full_name='P4 Student ' + suffix, internal_code='P4' + suffix,
    phone='P4-PRIVATE-PHONE', parent_contact='P4-PRIVATE-PARENT', notes='P4-PRIVATE-NOTES')
enrollment = Enrollment.objects.create(group=group, student=student, join_date=month)
TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=month)
for offset in range(12):
    LessonSession.objects.create(group=group, teacher=teacher, room=room,
        local_date=month + timedelta(days=offset), starts_at=time(23), ends_at=time(23, 30))
Path('.local/p4-demo.json').write_text(json.dumps({'enrollment': str(enrollment.pk),
    'student': str(student.pk), 'month': str(month)}), encoding='utf-8')
print('P4 synthetic fixtures ready; no real data.')
