"""Local synthetic P3 fixtures; run through dev.ps1 shell like seed_demo.py."""
import json
import secrets
from pathlib import Path

from django.conf import settings

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, Room, Student, TeachingAssignment

if not settings.DEBUG:
    raise RuntimeError('Faqat lokal DEBUG muhit.')
suffix = secrets.token_hex(4)
today = tashkent_today()
course = Course.objects.create(name='P3 course ' + suffix, monthly_price=573701)
room = Room.objects.create(name='P3 room ' + suffix, capacity=8)
group = Group.objects.create(name='P3 group ' + suffix, course=course, capacity=8,
                             start_date=today, monthly_price=543701, status='active')
teacher = User.objects.get(username='demo-teacher', is_active=True)
TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=today)
student = Student.objects.create(full_name='P3 Student ' + suffix, internal_code='P3' + suffix,
    phone='P3-PRIVATE-PHONE', parent_contact='P3-PRIVATE-PARENT', notes='P3-PRIVATE-NOTES')
Enrollment.objects.create(group=group, student=student, join_date=today, price_override=513701)
Path('.local/p3-demo.json').write_text(json.dumps({'group': str(group.pk), 'room': str(room.pk),
    'student': str(student.pk), 'today': today.isoformat()}), encoding='utf-8')
print('P3 synthetic fixtures ready.')
