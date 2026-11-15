"""Local synthetic coin fixtures. Does not seed production reward policies."""
import json
import secrets
from pathlib import Path

from django.conf import settings

from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, Student, TeachingAssignment

if not settings.DEBUG:
    raise RuntimeError('Faqat lokal DEBUG muhit.')
suffix = secrets.token_hex(4)
today = tashkent_today()
teacher = User.objects.get(username='demo-teacher', is_active=True)
course = Course.objects.create(name='P5 course ' + suffix, monthly_price=593701)
group = Group.objects.create(name='P5 group ' + suffix, course=course, capacity=8,
    start_date=today, monthly_price=583701, status='active')
student = Student.objects.create(full_name='P5 Student ' + suffix, internal_code='P5' + suffix,
    phone='P5-PRIVATE-PHONE', parent_contact='P5-PRIVATE-PARENT', notes='P5-PRIVATE-NOTES')
Enrollment.objects.create(group=group, student=student, join_date=today, price_override=573701)
TeachingAssignment.objects.create(group=group, teacher=teacher, start_date=today)
Path('.local/p5-demo.json').write_text(json.dumps({'group': str(group.pk), 'student': str(student.pk),
    'suffix': suffix}), encoding='utf-8')
print('P5 synthetic group/student ready; no lesson created.')
