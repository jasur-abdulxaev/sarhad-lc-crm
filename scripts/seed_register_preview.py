"""Add a weekly journal demo using the same services as the admin schedule form."""
import os
from datetime import time, timedelta

from django.conf import settings
from django.db import transaction

from accounts.models import User
from academics import lessons, services
from academics.models import Course, Group, Room, Student

if os.environ.get('SARHAD_ISOLATED_DB_KIND') != 'training' or '_training_' not in settings.DATABASES['default']['NAME']:
    raise RuntimeError('An isolated training database is required.')

today = lessons.tashkent_today()
name = 'Jurnal sinovi · Seshanba / Payshanba / Shanba'
with transaction.atomic():
    actor = User.objects.get(username='training-admin', role=User.Role.ADMIN, is_active=True)
    teacher = User.objects.get(username='preview-teacher', role=User.Role.TEACHER, is_active=True)
    if not Group.objects.filter(name=name).exists():
        course, _ = Course.objects.get_or_create(name='Teacher demo · Ingliz tili')
        room, _ = Room.objects.get_or_create(name='Jurnal sinovi · Xona', defaults={'capacity': 12})
        group = Group.objects.create(name=name, course=course, capacity=12, status='active', start_date=today)
        services.add_assignment(actor=actor, group_id=group.pk, teacher=teacher, start_date=today)
        for number in range(1, 5):
            student, _ = Student.objects.get_or_create(internal_code=f'REGISTER-DEMO-{number}', defaults={
                'full_name': f'Jurnal sinovi o‘quvchi {number}',
                'parent_contact_name': f'Sun’iy kontakt {number}',
                'parent_contact': f'+999 000 001 00{number}',
            })
            services.add_enrollment(actor=actor, group_id=group.pk, student=student, join_date=today)
        lessons.create_schedules(actor=actor, group_id=group.pk, room_id=room.pk, weekdays=[1, 3, 5],
            start_date=today, end_date=today + timedelta(days=62), starts_at=time(17), ends_at=time(18))
print('Weekly register preview ready.')
