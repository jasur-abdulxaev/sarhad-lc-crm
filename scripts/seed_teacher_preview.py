"""Add an idempotent teacher preview to the isolated training DB only."""
import json
import os
import secrets
from datetime import time, timedelta
from pathlib import Path
from django.conf import settings
from django.db import transaction
from accounts.models import User
from academics.lessons import tashkent_today
from academics.models import Course, Enrollment, Group, LessonSession, Room, SessionRoster, Student, TeachingAssignment

if os.environ.get('SARHAD_ISOLATED_DB_KIND') != 'training' or '_training_' not in settings.DATABASES['default']['NAME']:
    raise RuntimeError('Isolated training database required.')
path = Path('.local/teacher-preview.json')
preview = json.loads(path.read_text()) if path.exists() else {'accounts': {}}
if preview.get('database', settings.DATABASES['default']['NAME']) != settings.DATABASES['default']['NAME']:
    raise RuntimeError('Preview target mismatch; existing credentials preserved.')
today = tashkent_today()
with transaction.atomic():
    teachers = []
    for name, label in [('preview-teacher', 'Sinov o‘qituvchi'), ('preview-other', 'Boshqa sinov o‘qituvchi')]:
        user = User.objects.filter(username=name).first()
        if user and (name not in preview['accounts'] or user.role != 'TEACHER'):
            raise RuntimeError('Reserved preview account collision; existing account preserved.')
        if user is None:
            password = secrets.token_urlsafe(24)
            user = User.objects.create_user(username=name, first_name=label, role='TEACHER', password=password, must_change_password=False)
            preview['accounts'][name] = {'password': password, 'id': str(user.pk)}
        teachers.append(user)
    course, _ = Course.objects.get_or_create(name='Teacher demo · Ingliz tili', defaults={'monthly_price': 500000})
    room, _ = Room.objects.get_or_create(name='Teacher demo · Xona', defaults={'capacity': 20})
    for index, teacher in enumerate(teachers):
        group, _ = Group.objects.get_or_create(name=f'Teacher demo · Guruh {index + 1}', defaults={
            'course': course, 'capacity': 20, 'start_date': today - timedelta(days=7), 'status': 'active', 'monthly_price': 500000})
        TeachingAssignment.objects.get_or_create(group=group, teacher=teacher, defaults={'start_date': today - timedelta(days=7)})
        students = []
        for item in range(3):
            student, _ = Student.objects.get_or_create(internal_code=f'TEACHER-DEMO-{index}-{item}', defaults={
                'full_name': f'Sun’iy o‘quvchi {index + 1}-{item + 1}', 'phone': 'PRIVATE-DEMO-CONTACT', 'notes': 'PRIVATE-DEMO-NOTES'})
            Enrollment.objects.get_or_create(group=group, student=student, defaults={'join_date': today - timedelta(days=7)})
            students.append(student)
        sessions = []
        for offset in [-1, 0, 1]:
            lesson, _ = LessonSession.objects.get_or_create(group=group, local_date=today + timedelta(days=offset), defaults={
                'teacher': teacher, 'room': room, 'starts_at': time(14 + index, 0), 'ends_at': time(15 + index, 0)})
            for student in students:
                SessionRoster.objects.get_or_create(session=lesson, student=student)
            sessions.append(str(lesson.pk))
        preview['own' if index == 0 else 'foreign'] = {'group': str(group.pk), 'students': [str(s.pk) for s in students], 'lessons': sessions}
preview['database'] = settings.DATABASES['default']['NAME']
path.write_text(json.dumps(preview), encoding='utf-8')
print('Teacher preview ready; existing training data preserved; credentials stay in ignored .local/teacher-preview.json.')
