from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, transaction
from django.http import Http404
from django.test import Client, TestCase, TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from . import selectors, services
from .models import AuditEvent, Course, Enrollment, Group, LessonSession, Room, Student, TeachingAssignment


class DataMixin:
    @classmethod
    def setUpTestData(cls):
        cls.today = timezone.localdate()
        cls.start = cls.today - timedelta(days=30)
        cls.owner = User.objects.create_user(username='owner', role='SUPERADMIN', must_change_password=False)
        cls.admin = User.objects.create_user(username='admin', role='ADMIN', must_change_password=False)
        cls.teacher = User.objects.create_user(username='teacher', role='TEACHER', must_change_password=False)
        cls.other = User.objects.create_user(username='other', role='TEACHER', must_change_password=False)
        cls.course = Course.objects.create(name='English', monthly_price=713501)
        cls.group = Group.objects.create(name='English A', course=cls.course, capacity=2,
                                        start_date=cls.start, monthly_price=681301, status='active')
        cls.foreign_group = Group.objects.create(name='Foreign', course=cls.course, capacity=2,
                                                start_date=cls.start, status='active')
        cls.student = Student.objects.create(internal_code='S001', full_name='Own student', phone='PRIVATE-PHONE',
                                             parent_contact='+999000000001', parent_contact_name='Guardian Test', notes='PRIVATE-NOTES')
        cls.foreign = Student.objects.create(internal_code='S002', full_name='Foreign student', parent_contact='+999000000002', parent_contact_name='FOREIGN-GUARDIAN')
        TeachingAssignment.objects.create(group=cls.group, teacher=cls.teacher, start_date=cls.start)
        TeachingAssignment.objects.create(group=cls.foreign_group, teacher=cls.other, start_date=cls.start)
        Enrollment.objects.create(group=cls.group, student=cls.student, join_date=cls.start, price_override=647301)
        Enrollment.objects.create(group=cls.foreign_group, student=cls.foreign, join_date=cls.start)

    def login_as(self, user, client=None):
        client = client or self.client
        client.force_login(user)
        session = client.session
        session['account_version'] = user.session_version
        session.save()
        return client


@override_settings(SECURE_SSL_REDIRECT=False)
class AcademicsTests(DataMixin, TestCase):
    def test_student_requires_parent_name_and_valid_phone(self):
        self.login_as(self.admin)
        data = {'internal_code': 'CONTACT-1', 'full_name': 'Student with guardian', 'status': 'active'}
        for extra in [{}, {'parent_contact_name': 'Guardian Demo'}, {'parent_contact': '+999000000003'},
                      {'parent_contact_name': 'Guardian Demo', 'parent_contact': 'not-a-phone'}]:
            response = self.client.post('/center/students/new/', {**data, **extra})
            self.assertEqual(response.status_code, 400)
            self.assertFalse(Student.objects.filter(full_name='Student with guardian').exists())
        response = self.client.post('/center/students/new/', {**data,
            'parent_contact_name': 'Guardian Demo', 'parent_contact': '+999 000 000 003'})
        self.assertEqual(response.status_code, 302)
        detail = self.client.get(response.url)
        self.assertContains(detail, 'Guardian Demo')
        self.assertContains(detail, '+999 000 000 003')
        self.assertNotContains(detail, 'tel:')

    def test_new_students_get_sequential_unique_codes(self):
        # Owner 2026-12-21: the admin does not invent IDs; the system numbers students SLC-00001, SLC-00002, ...
        Student.objects.create(internal_code='SLC-00041', full_name='Imported earlier')
        self.login_as(self.admin)
        form = self.client.get('/center/students/new/').context['form']
        self.assertNotIn('internal_code', form.fields)
        codes = []
        for name in ('Doniyor Karimov', 'Imrona Aliyeva'):
            response = self.client.post('/center/students/new/', {'full_name': name, 'status': 'active',
                'parent_contact_name': 'Guardian Demo', 'parent_contact': '+999000000003', 'internal_code': 'HACK-1'})
            self.assertEqual(response.status_code, 302)
            codes.append(Student.objects.get(full_name=name).internal_code)
        self.assertEqual(codes, ['SLC-00042', 'SLC-00043'])
        student = Student.objects.get(full_name='Doniyor Karimov')
        self.client.post(f'/center/students/{student.pk}/edit/', {'full_name': 'Doniyor K.', 'status': 'active',
            'parent_contact_name': 'Guardian Demo', 'parent_contact': '+999000000003', 'expected_version': student.version})
        student.refresh_from_db()
        self.assertEqual((student.full_name, student.internal_code), ('Doniyor K.', 'SLC-00042'))

    def test_legacy_contact_is_preserved_but_required_before_new_enrollment(self):
        legacy = Student.objects.create(internal_code='LEGACY-C', full_name='Legacy student')
        self.login_as(self.admin)
        with self.assertRaises(ValidationError):
            services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=legacy, join_date=self.today)
        response = self.client.post(f'/center/groups/{self.group.pk}/enrollments/add/',
            {'student': str(legacy.pk), 'join_date': self.today})
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Kontaktni to‘ldirish', status_code=400)
        self.assertFalse(Enrollment.objects.filter(student=legacy).exists())
        legacy.refresh_from_db()
        self.assertEqual((legacy.parent_contact, legacy.parent_contact_name), ('', ''))
        response = self.client.post(f'/center/students/{legacy.pk}/edit/?group={self.group.pk}', {
            'internal_code': legacy.internal_code, 'full_name': legacy.full_name, 'status': 'active',
            'parent_contact': '+999000000003', 'parent_contact_name': 'Guardian Demo', 'expected_version': legacy.version})
        self.assertRedirects(response, f'/center/groups/{self.group.pk}/enrollments/add/?student={legacy.pk}')
        services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=legacy, join_date=self.today)
        self.assertTrue(Enrollment.objects.filter(student=legacy).exists())

    def test_teacher_does_not_receive_legacy_freeform_contact_notes(self):
        Student.objects.filter(pk=self.student.pk).update(parent_contact='LEGACY-FREEFORM-NOTE')
        self.login_as(self.teacher)
        for path in [f'/center/teaching/students/{self.student.pk}/', f'/center/teaching/groups/{self.group.pk}/']:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, 'LEGACY-FREEFORM-NOTE')
        self.student.refresh_from_db()
        self.assertEqual(self.student.parent_contact, 'LEGACY-FREEFORM-NOTE')

    def test_group_setup_guides_teacher_students_then_schedule(self):
        self.login_as(self.admin)
        group = Group.objects.create(name='Setup group', course=self.course, capacity=2,
            start_date=self.start, status='active')
        url = f'/center/groups/{group.pk}/'
        response = self.client.get(url)
        self.assertEqual(response.context['next_step'], 'teacher')
        self.assertContains(response, 'O‘qituvchi tanlash')
        self.assertNotContains(response, 'Jadval tuzish')
        TeachingAssignment.objects.create(group=group, teacher=self.teacher, start_date=self.start)
        response = self.client.get(url)
        self.assertEqual(response.context['next_step'], 'students')
        Enrollment.objects.create(group=group, student=self.student, join_date=self.start)
        response = self.client.get(url)
        self.assertEqual(response.context['next_step'], 'schedule')
        self.assertContains(response, 'Jadval tuzish')
        from .models import LessonSession
        room = Room.objects.create(name='Setup room', capacity=2)
        from datetime import time
        LessonSession.objects.create(group=group, teacher=self.teacher, room=room, local_date=self.today,
            starts_at=time(9), ends_at=time(10))
        response = self.client.get(url)
        self.assertTrue(response.context['ready'])
        self.assertNotContains(response, 'data-setup-step=')
        self.assertEqual(self.client.get(url + '?tab=invalid').context['tab'], 'students')
        Group.objects.filter(pk=group.pk).update(status='draft')
        response = self.client.get(url)
        self.assertFalse(response.context['ready'])
        self.assertContains(response, 'Guruhni faollashtirish')
        Group.objects.filter(pk=group.pk).update(status='archived')
        response = self.client.get(url)
        self.assertFalse(response.context['can_setup'])
        self.assertNotContains(response, 'data-setup-step=')
        self.login_as(self.teacher)
        for tab in ['students', 'schedule', 'history']:
            self.assertEqual(self.client.get(url, {'tab': tab}).status_code, 403)

    def test_group_current_members_and_teacher_are_separate_from_history(self):
        self.login_as(self.admin)
        self.teacher.first_name = 'PAST-ONLY-TEACHER'
        self.teacher.save()
        TeachingAssignment.objects.filter(group=self.group).update(end_date=self.today - timedelta(days=1))
        TeachingAssignment.objects.create(group=self.group, teacher=self.other, start_date=self.today)
        Enrollment.objects.filter(group=self.group).update(leave_date=self.today - timedelta(days=1))
        Enrollment.objects.create(group=self.group, student=self.foreign, join_date=self.today)
        url = f'/center/groups/{self.group.pk}/'
        response = self.client.get(url)
        self.assertContains(response, self.foreign.full_name)
        self.assertNotContains(response, self.student.full_name)
        self.assertNotContains(response, 'PAST-ONLY-TEACHER')
        history = self.client.get(url, {'tab': 'history'})
        self.assertContains(history, self.student.full_name)
        self.assertContains(history, 'PAST-ONLY-TEACHER')
        self.assertEqual(self.group.enrollments.count(), 2)
        self.assertEqual(self.group.assignments.count(), 2)

    def test_new_student_returns_to_group_for_explicit_enrollment(self):
        self.login_as(self.admin)
        response = self.client.post(f'/center/students/new/?group={self.group.pk}', {
            'internal_code': 'HANDOFF-1', 'full_name': 'New via group', 'status': 'active', 'parent_contact': '+999000000003', 'parent_contact_name': 'Guardian Demo'})
        student = Student.objects.get(full_name='New via group')
        self.assertRedirects(response, f'/center/groups/{self.group.pk}/enrollments/add/?student={student.pk}')
        form = self.client.get(response.url).context['form']
        self.assertEqual(str(form['student'].value()), str(student.pk))
        self.assertFalse(Enrollment.objects.filter(student=student).exists())
        self.assertEqual(self.client.get('/center/students/new/?group=invalid').status_code, 404)

    def test_course_to_group_prefills_price_and_rejects_invalid_course(self):
        self.login_as(self.admin)
        response = self.client.get('/center/groups/new/', {'course': self.course.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['form']['monthly_price'].value(), self.course.monthly_price)
        self.assertEqual(response.context['form']['course'].value(), self.course.pk)
        self.assertEqual(self.client.get('/center/groups/new/?course=invalid').status_code, 404)

    def test_student_cannot_sit_in_two_groups_at_the_same_time(self):
        # Owner 2026-12-21: one student in Math and English is fine, but not in two lessons at once.
        from datetime import time
        from . import lessons
        day = self.today + timedelta(days=2)
        room_a = Room.objects.create(name='Clash room A', capacity=10)
        room_b = Room.objects.create(name='Clash room B', capacity=10)
        lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room_a.pk, local_date=day,
                               starts_at=time(10), ends_at=time(11))
        math = Group.objects.create(name='Math clash', course=self.course, capacity=5, start_date=self.start, status='active')
        TeachingAssignment.objects.create(group=math, teacher=self.other, start_date=self.start)
        overlapping = lessons.create_session(actor=self.admin, group_id=math.pk, room_id=room_b.pk, local_date=day,
                                             starts_at=time(10, 30), ends_at=time(11, 30))
        with self.assertRaisesMessage(ValidationError, '«English A» guruhida darsda'):
            services.add_enrollment(actor=self.admin, group_id=math.pk, student=self.student, join_date=self.today)
        self.assertFalse(Enrollment.objects.filter(group=math, student=self.student).exists())
        # Moving the Math lesson to a free time lets the student join both groups.
        LessonSession.objects.filter(pk=overlapping.pk).update(starts_at=time(12), ends_at=time(13))
        services.add_enrollment(actor=self.admin, group_id=math.pk, student=self.student, join_date=self.today)
        self.assertEqual(Enrollment.objects.filter(student=self.student).count(), 2)
        # A new lesson that would put the shared student in two places at once is refused.
        with self.assertRaisesMessage(ValidationError, 'Own student shu vaqtda «Math clash» guruhida darsda'):
            lessons.create_session(actor=self.admin, group_id=self.group.pk, room_id=room_a.pk, local_date=day,
                                   starts_at=time(12, 30), ends_at=time(13, 30))

    def test_duplicate_names_are_explained_in_plain_words(self):
        # Owner 2026-12-21: "Constraint unique_group_name is violated" became a plain message on the name field.
        Room.objects.create(name='Room 5', capacity=12)
        self.login_as(self.admin)
        cases = [('groups', {'name': 'english a', 'course': self.course.pk, 'capacity': 2, 'start_date': self.today,
                             'planned_weekdays': ['0'], 'status': 'draft', 'monthly_price': 0}, 'Bu nomdagi guruh allaqachon bor.'),
                 ('courses', {'name': 'ENGLISH', 'monthly_price': 0, 'is_active': 'on'}, 'Bu nomdagi kurs allaqachon bor.'),
                 ('rooms', {'name': 'room 5', 'capacity': 12, 'is_active': 'on'}, 'Bu nomdagi xona allaqachon bor.')]
        for kind, data, message in cases:
            response = self.client.post(f'/center/{kind}/new/', data)
            self.assertEqual(response.status_code, 400, kind)
            self.assertIn(message, ' '.join(response.context['form'].errors.get('name', [])))
            self.assertNotContains(response, 'Constraint', status_code=400)

    def test_course_and_room_lists_read_as_tables(self):
        # Owner 2026-12-21: courses show open groups and current students; rooms show this week's lessons.
        Course.objects.create(name='Old subject', is_active=False)
        Room.objects.create(name='Room 7', capacity=9)
        self.login_as(self.admin)
        response = self.client.get('/center/courses/')
        self.assertTemplateUsed(response, 'academics/catalog_list.html')
        row = next(c for c in response.context['page'] if c.pk == self.course.pk)
        self.assertEqual((row.groups, row.pupils), (2, 2))
        self.assertEqual(response.context['counts'], {'active': 1, 'archived': 1})
        self.assertContains(response, 'Tahrirlash')
        self.assertContains(response, '713')
        archived = self.client.get('/center/courses/', {'state': 'archived'})
        self.assertEqual([c.name for c in archived.context['page']], ['Old subject'])
        rooms = self.client.get('/center/rooms/')
        self.assertEqual([(r.name, r.week_lessons) for r in rooms.context['page']], [('Room 7', 0)])
        self.login_as(self.owner)
        self.assertNotContains(self.client.get('/center/courses/'), 'Tahrirlash')

    def test_active_group_is_created_with_teacher_and_lessons_in_one_form(self):
        # Owner 2026-12-21: group, teacher, days, time and room in one form; lessons are created on save.
        self.login_as(self.admin)
        url = reverse('academics:create', args=['groups'])
        room = Room.objects.create(name='One form room', capacity=10)
        small = Room.objects.create(name='Small room', capacity=4)
        tomorrow = self.today + timedelta(days=1)
        data = {'name': 'Beta', 'course': self.course.pk, 'capacity': 10, 'start_date': self.today,
                'end_date': self.today + timedelta(days=20), 'planned_weekdays': [str(self.today.weekday()), str(tomorrow.weekday())],
                'status': 'active', 'monthly_price': '', 'teacher': self.other.pk}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.context['form'].errors), {'room', 'starts_at', 'ends_at'})
        response = self.client.post(url, {**data, 'room': small.pk, 'starts_at': '15:00', 'ends_at': '14:00'})
        self.assertEqual(set(response.context['form'].errors), {'room', 'ends_at'})
        self.assertFalse(Group.objects.filter(name='Beta').exists())
        response = self.client.post(url, {**data, 'room': room.pk, 'starts_at': '19:00', 'ends_at': '19:30'})
        group = Group.objects.get(name='Beta')
        self.assertRedirects(response, reverse('academics:detail', args=['groups', group.pk]))
        lessons = list(group.lessons.order_by('local_date').values_list('local_date', 'room_id', 'teacher_id'))
        expected = [self.today + timedelta(days=d) for d in range(21)
                    if (self.today + timedelta(days=d)).weekday() in (self.today.weekday(), tomorrow.weekday())]
        self.assertEqual([row[0] for row in lessons], expected)
        self.assertEqual({row[1:] for row in lessons}, {(room.pk, self.other.pk)})
        # A clash with that room and time refuses the whole form: no group, no teacher link.
        response = self.client.post(url, {**data, 'name': 'Gamma', 'teacher': self.teacher.pk, 'room': room.pk,
                                          'starts_at': '19:00', 'ends_at': '19:30'})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Group.objects.filter(name='Gamma').exists())

    def test_group_is_created_with_its_teacher_and_course_price(self):
        # Owner 2026-12-21: the teacher is picked on the group form; a blank price takes the course price.
        self.login_as(self.admin)
        url = reverse('academics:create', args=['groups'])
        data = {'name': 'Alfa Pro', 'course': self.course.pk, 'capacity': 10, 'start_date': self.today,
                'planned_weekdays': ['0', '2'], 'status': 'draft', 'monthly_price': ''}
        self.assertEqual(self.client.post(url, data).status_code, 400)
        self.assertFalse(Group.objects.filter(name='Alfa Pro').exists())
        response = self.client.post(url, {**data, 'teacher': self.other.pk})
        group = Group.objects.get(name='Alfa Pro')
        self.assertRedirects(response, reverse('academics:detail', args=['groups', group.pk]))
        self.assertEqual(group.monthly_price, self.course.monthly_price)
        self.assertEqual(list(group.assignments.values_list('teacher_id', 'start_date')), [(self.other.pk, self.today)])
        self.assertNotIn('teacher', self.client.get(reverse('academics:edit', args=['groups', group.pk])).context['form'].fields)

    def test_new_student_joins_the_chosen_group_in_one_step(self):
        self.login_as(self.admin)
        url = reverse('academics:create', args=['students'])
        contact = {'status': 'active', 'parent_contact_name': 'Guardian Demo', 'parent_contact': '+999000000003'}
        response = self.client.post(url, {'full_name': 'Ibrohim Aliyev', 'group': self.group.pk, **contact})
        student = Student.objects.get(full_name='Ibrohim Aliyev')
        self.assertRedirects(response, reverse('academics:detail', args=['groups', self.group.pk]))
        self.assertEqual(list(student.enrollments.values_list('group_id', 'join_date')), [(self.group.pk, self.today)])
        # The group is now full (capacity 2): nothing is half-created when the enrollment is refused.
        response = self.client.post(url, {'full_name': 'Islom Karimov', 'group': self.group.pk, **contact})
        self.assertContains(response, 'Guruh sig‘imi to‘lgan.', status_code=400)
        self.assertFalse(Student.objects.filter(full_name='Islom Karimov').exists())
        self.assertNotIn('group', self.client.get(reverse('academics:edit', args=['students', student.pk])).context['form'].fields)

    def test_new_group_requires_days_and_prefills_its_schedule(self):
        self.login_as(self.admin)
        url = reverse('academics:create', args=['groups'])
        data = {'name': 'Group with planned weekdays', 'course': self.course.pk, 'capacity': 8,
                'start_date': self.today, 'monthly_price': 0, 'status': 'draft', 'teacher': self.teacher.pk}
        response = self.client.post(url, data)
        self.assertContains(response, 'Kamida bitta dars kunini tanlang.', status_code=400)
        self.assertEqual(self.client.post(url, {**data, 'planned_weekdays': ['7']}).status_code, 400)
        self.assertFalse(Group.objects.filter(name=data['name']).exists())

        response = self.client.post(url, {**data, 'planned_weekdays': ['3', '1', '3']})
        group = Group.objects.get(name=data['name'])
        self.assertRedirects(response, reverse('academics:detail', args=['groups', group.pk]))
        self.assertEqual(group.planned_weekdays, [1, 3])
        self.assertFalse(group.lessons.exists())
        Group.objects.filter(pk=group.pk).update(status='active')
        schedule_url = reverse('academics:schedule-create')
        schedule_form = self.client.get(schedule_url, {'group': group.pk}).context['form']
        self.assertEqual(schedule_form['weekdays'].value(), [1, 3])

        room = Room.objects.create(name='Planned days room', capacity=8)
        self.assertTrue(group.assignments.filter(teacher=self.teacher, start_date=self.today).exists())
        response = self.client.post(schedule_url, {
            'group_id': group.pk, 'room_id': room.pk, 'weekdays': schedule_form['weekdays'].value(),
            'start_date': self.today, 'end_date': self.today + timedelta(days=13),
            'starts_at': '10:00', 'ends_at': '11:00',
        })
        self.assertRedirects(response, reverse('academics:lessons'))
        expected_dates = [self.today + timedelta(days=offset) for offset in range(14)
                          if (self.today.weekday() + offset) % 7 in (1, 3)]
        self.assertEqual(list(group.lessons.values_list('local_date', flat=True)), expected_dates)

    def test_teacher_profile_and_filtered_lessons_do_not_expose_foreign_data(self):
        self.login_as(self.teacher)
        response = self.client.get('/profile/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.teacher.username)
        self.assertNotContains(response, 'PRIVATE-PHONE')
        response = self.client.get(f'/center/lessons/?group={self.foreign_group.pk}&day=today')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Foreign')
        self.assertNotContains(response, 'To‘lovlar')
        self.assertNotContains(response, 'Hisobot va maosh')
        self.assertEqual(self.client.get('/center/lessons/?group=invalid').status_code, 200)

    def test_course_status_select_saves_inactive_without_deleting_history(self):
        self.login_as(self.admin)
        response = self.client.get(f'/center/courses/{self.course.pk}/edit/')
        self.assertContains(response, 'Foydalanish holati')
        self.assertContains(response, 'yangi faol guruh')
        response = self.client.post(f'/center/courses/{self.course.pk}/edit/', {
            'name': self.course.name, 'monthly_price': self.course.monthly_price,
            'is_active': 'False', 'expected_version': self.course.version,
        })
        self.assertEqual(response.status_code, 302)
        self.course.refresh_from_db()
        self.assertFalse(self.course.is_active)
        self.assertTrue(Group.objects.filter(pk=self.group.pk, course=self.course).exists())

    def test_admin_onboarding_create_edit_and_archive(self):
        self.login_as(self.admin)
        for kind, data in [
            ('courses', {'name': 'Mathematics', 'description': 'Basics', 'monthly_price': 400000, 'is_active': 'on'}),
            ('rooms', {'name': 'Room A', 'capacity': 12, 'is_active': 'on'}),
            ('students', {'internal_code': 's003', 'full_name': 'New Student', 'status': 'active', 'parent_contact': '+999000000003', 'parent_contact_name': 'Guardian Demo'}),
            ('groups', {'name': 'New Group', 'course': self.course.pk, 'capacity': 12,
                        'start_date': self.today, 'planned_weekdays': ['0'], 'monthly_price': 400000, 'status': 'active',
                        'teacher': self.teacher.pk, 'room': Room.objects.create(name='Onboarding room', capacity=12).pk,
                        'starts_at': '09:00', 'ends_at': '10:00'}),
        ]:
            response = self.client.post(f'/center/{kind}/new/', data)
            self.assertEqual(response.status_code, 302, response.content)
            detail = self.client.get(response.url)
            self.assertEqual(detail.status_code, 200)
        self.assertRegex(Student.objects.get(full_name='New Student').internal_code, r'^SLC-\d{5}$')
        course = Course.objects.get(name='Mathematics')
        response = self.client.post(f'/center/courses/{course.pk}/edit/', {
            'name': course.name, 'description': 'Changed', 'monthly_price': 450000,
            'is_active': 'on', 'expected_version': course.version,
        })
        self.assertEqual(response.status_code, 302)
        course.refresh_from_db()
        event = AuditEvent.objects.filter(entity_id=course.pk, action='updated').get()
        self.assertEqual(event.changes['before']['monthly_price'], '400000')
        self.assertEqual(event.changes['after']['monthly_price'], '450000')
        response = self.client.post(f'/center/courses/{course.pk}/archive/', {
            'reason': 'No longer offered', 'expected_version': course.version,
        })
        self.assertEqual(response.status_code, 302)
        course.refresh_from_db()
        self.assertFalse(course.is_active)

    def test_teacher_management_read_write_denied(self):
        self.login_as(self.teacher)
        paths = ['/center/courses/', '/center/courses/new/', '/center/rooms/', '/center/students/',
                 '/center/teachers/', '/center/audit/', f'/center/students/{self.student.pk}/',
                 f'/center/teachers/{self.other.pk}/edit/', f'/center/groups/{self.group.pk}/enrollments/add/']
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 403, path)
            self.assertEqual(self.client.post(path, {}).status_code, 403, path)
        with self.assertRaises(PermissionDenied):
            services.save_record(actor=self.teacher, model=Room, data={'name': 'Nope', 'capacity': 8})

    def test_teacher_own_projection_excludes_private_financial_fields(self):
        self.login_as(self.teacher)
        response = self.client.get(f'/center/teaching/groups/{self.group.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student.full_name)
        self.assertNotContains(response, self.foreign.full_name)
        student = self.client.get(f'/center/teaching/students/{self.student.pk}/')
        self.assertEqual(student.status_code, 200)
        for secret in ['PRIVATE-PHONE', 'PRIVATE-NOTES', 'FOREIGN-GUARDIAN', '+999000000002', '713501', '681301', '647301']:
            self.assertNotContains(response, secret)
            self.assertNotContains(student, secret)
        for allowed in ['Guardian Test', '+999000000001']:
            self.assertContains(response, allowed)
            self.assertContains(student, allowed)
        self.assertNotContains(student, 'tel:')
        projection = selectors.teacher_student_detail(self.teacher, self.student.pk)
        self.assertEqual(set(projection), {'id', 'internal_code', 'full_name', 'status', 'groups', 'parent_contact', 'parent_contact_name'})
        group = selectors.teacher_group_detail(self.teacher, self.group.pk)
        self.assertEqual(set(group), {'id', 'name', 'course__name', 'status', 'students'})

    def test_teacher_foreign_ids_are_404(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(f'/center/teaching/groups/{self.foreign_group.pk}/').status_code, 404)
        self.assertEqual(self.client.get(f'/center/teaching/students/{self.foreign.pk}/').status_code, 404)

    def test_expired_assignment_cannot_borrow_other_teachers_current_assignment(self):
        TeachingAssignment.objects.filter(group=self.group).update(end_date=self.today - timedelta(days=1))
        TeachingAssignment.objects.create(group=self.group, teacher=self.other, start_date=self.today)
        self.assertFalse(selectors.current_groups(self.teacher).filter(pk=self.group.pk).exists())
        with self.assertRaises(Http404):
            selectors.teacher_student_detail(self.teacher, self.student.pk)

    def test_future_assignment_and_future_enrollment_are_not_visible(self):
        TeachingAssignment.objects.filter(group=self.group).update(start_date=self.today + timedelta(days=1))
        self.assertEqual(selectors.teacher_group_rows(self.teacher), [])
        TeachingAssignment.objects.filter(group=self.group).update(start_date=self.start)
        Enrollment.objects.filter(group=self.group).update(join_date=self.today + timedelta(days=1))
        self.assertEqual(selectors.teacher_group_detail(self.teacher, self.group.pk)['students'], [])

    def test_student_other_groups_not_disclosed(self):
        Enrollment.objects.create(group=self.foreign_group, student=self.student, join_date=self.start)
        projection = selectors.teacher_student_detail(self.teacher, self.student.pk)
        self.assertEqual(len(projection['groups']), 1)
        self.assertEqual(projection['groups'][0]['group_id'], self.group.pk)

    def test_duplicate_enrollment_and_overlap_blocked_in_service_and_database(self):
        with self.assertRaises(ValidationError):
            services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=self.student, join_date=self.today)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Enrollment.objects.create(group=self.group, student=self.student, join_date=self.today)
        self.assertEqual(Enrollment.objects.filter(group=self.group, student=self.student).count(), 1)

    def test_backdated_enrollment_is_rejected(self):
        with self.assertRaisesMessage(ValidationError, 'bugun yoki kelajakda'):
            services.add_enrollment(actor=self.admin, group_id=self.foreign_group.pk, student=self.student,
                                    join_date=self.today - timedelta(days=1))
        self.assertFalse(Enrollment.objects.filter(group=self.foreign_group, student=self.student).exists())

    def test_adjacent_periods_preserve_history(self):
        previous = Enrollment.objects.get(group=self.group, student=self.student)
        services.close_period(actor=self.admin, model=Enrollment, pk=previous.pk, end_date=self.today,
                              expected_version=previous.version, reason='Transfer')
        next_period = services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=self.student,
                                              join_date=self.today + timedelta(days=1))
        self.assertNotEqual(previous.pk, next_period.pk)
        self.assertEqual(Enrollment.objects.filter(group=self.group, student=self.student).count(), 2)

    def test_assignment_requires_active_teacher_and_no_overlap(self):
        with self.assertRaises(ValidationError):
            services.add_assignment(actor=self.admin, group_id=self.group.pk, teacher=self.other, start_date=self.today)
        TeachingAssignment.objects.filter(group=self.foreign_group).delete()
        with self.assertRaises(ValidationError):
            services.add_assignment(actor=self.admin, group_id=self.foreign_group.pk, teacher=self.owner, start_date=self.today)
        with self.assertRaises(IntegrityError), transaction.atomic():
            TeachingAssignment.objects.create(group=self.group, teacher=self.other, start_date=self.today)

    def test_invalid_dates_capacity_and_money_rejected(self):
        for data in [{'name': 'Bad', 'capacity': 0}, {'name': 'Bad', 'capacity': -1}]:
            with self.assertRaises(ValidationError):
                services.save_record(actor=self.admin, model=Room, data=data)
        with self.assertRaises(ValidationError):
            services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=self.foreign,
                                     join_date=self.today, leave_date=self.today - timedelta(days=1))
        with self.assertRaises(ValidationError):
            services.save_record(actor=self.admin, model=Course, data={'name': 'Bad', 'monthly_price': -1})

    def test_capacity_and_shrink_guard(self):
        services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=self.foreign, join_date=self.today)
        third = Student.objects.create(internal_code='S003', full_name='Third', parent_contact='+999000000003', parent_contact_name='Guardian Third')
        with self.assertRaises(ValidationError):
            services.add_enrollment(actor=self.admin, group_id=self.group.pk, student=third, join_date=self.today)
        with self.assertRaises(ValidationError):
            services.save_record(actor=self.admin, model=Group, pk=self.group.pk,
                                 expected_version=self.group.version, data={'capacity': 1})

    def test_archive_preserves_links_and_hides_teacher_scope(self):
        services.archive_record(actor=self.admin, model=Group, pk=self.group.pk,
                                expected_version=self.group.version, reason='Finished')
        self.assertTrue(Enrollment.objects.filter(group=self.group, student=self.student).exists())
        self.assertTrue(TeachingAssignment.objects.filter(group=self.group).exists())
        self.assertEqual(selectors.teacher_group_rows(self.teacher), [])

    def test_stale_version_returns_409_and_cannot_overwrite(self):
        self.login_as(self.admin)
        data = {'name': self.course.name, 'description': '', 'monthly_price': 100,
                'is_active': 'on', 'expected_version': self.course.version}
        self.assertEqual(self.client.post(f'/center/courses/{self.course.pk}/edit/', data).status_code, 302)
        data['monthly_price'] = 200
        self.assertEqual(self.client.post(f'/center/courses/{self.course.pk}/edit/', data).status_code, 409)
        self.course.refresh_from_db()
        self.assertEqual(self.course.monthly_price, 100)

    def test_audit_failure_rolls_back_business_write(self):
        with patch('academics.services.AuditEvent.objects.create', side_effect=RuntimeError('test')):
            with self.assertRaises(RuntimeError):
                services.save_record(actor=self.admin, model=Room, data={'name': 'Rollback', 'capacity': 10})
        self.assertFalse(Room.objects.filter(name='Rollback').exists())

    def test_teacher_profile_audit_does_not_copy_contact_or_notes(self):
        services.save_teacher(actor=self.admin, teacher_id=self.teacher.pk, first_name='Updated', last_name='',
                              private_contact='PRIVATE-CONTACT', notes='PRIVATE-NOTES', expected_version=0)
        event = AuditEvent.objects.get(action='teacher.updated')
        self.assertNotIn('PRIVATE', str(event.changes))
        with self.assertRaises(services.Conflict):
            services.save_teacher(actor=self.admin, teacher_id=self.teacher.pk, first_name='Stale', last_name='',
                                  private_contact='', notes='', expected_version=0)

    def test_case_insensitive_unique_names(self):
        with self.assertRaises(ValidationError):
            services.save_record(actor=self.admin, model=Course, data={'name': 'english', 'monthly_price': 0})

    def test_group_course_and_period_history_cannot_be_rewritten(self):
        another = Course.objects.create(name='Another course')
        with self.assertRaises(ValidationError):
            services.save_record(actor=self.admin, model=Group, pk=self.group.pk,
                                 expected_version=self.group.version, data={'course': another})
        with self.assertRaises(ValidationError):
            services.save_record(actor=self.admin, model=Group, pk=self.group.pk,
                                 expected_version=self.group.version, data={'start_date': self.today})
        enrollment = Enrollment.objects.get(group=self.group, student=self.student)
        with self.assertRaises(ValidationError):
            services.close_period(actor=self.admin, model=Enrollment, pk=enrollment.pk,
                                  end_date=self.today - timedelta(days=1), expected_version=enrollment.version, reason='Past rewrite')

    def test_teacher_profile_get_does_not_write_and_post_uses_version(self):
        self.login_as(self.admin)
        from .models import TeacherProfile
        page = self.client.get(f'/center/teachers/{self.teacher.pk}/edit/')
        self.assertEqual(page.status_code, 200)
        self.assertFalse(TeacherProfile.objects.filter(user=self.teacher).exists())
        data = {'first_name': 'Updated', 'last_name': '', 'private_contact': 'PRIVATE',
                'notes': '', 'expected_version': 0}
        self.assertEqual(self.client.post(f'/center/teachers/{self.teacher.pk}/edit/', data).status_code, 302)
        self.assertEqual(self.client.post(f'/center/teachers/{self.teacher.pk}/edit/', data).status_code, 409)

    def test_search_pagination_and_archive_filter(self):
        self.login_as(self.admin)
        Student.objects.bulk_create([Student(internal_code=f'B{i}', full_name=f'Bulk {i:02}') for i in range(30)])
        response = self.client.get('/center/students/?q=Bulk')
        self.assertEqual(len(response.context['page']), 25)
        self.assertEqual(response.context['page'].paginator.count, 30)
        self.assertEqual(len(self.client.get('/center/students/?q=Bulk&page=2').context['page']), 5)
        services.archive_record(actor=self.admin, model=Student, pk=self.student.pk,
                                expected_version=self.student.version, reason='Left')
        archived = self.client.get('/center/students/?state=archived')
        self.assertContains(archived, self.student.full_name)

    def test_csrf_required_and_unauthenticated_redirected(self):
        self.assertEqual(self.client.get('/center/students/').status_code, 302)
        client = self.login_as(self.admin, Client(enforce_csrf_checks=True))
        self.assertEqual(client.post('/center/students/new/', {}).status_code, 403)


@override_settings(SECURE_SSL_REDIRECT=False)
class EnrollmentConcurrencyTests(TransactionTestCase):
    def test_two_admins_cannot_claim_last_seat(self):
        today = timezone.localdate()
        course = Course.objects.create(name='Course')
        group = Group.objects.create(name='Last seat', course=course, start_date=today, capacity=1, status='active')
        admins = [User.objects.create_user(username=f'admin{i}', role='ADMIN') for i in range(2)]
        students = [Student.objects.create(internal_code=f'S{i}', full_name=f'Student{i}', parent_contact='+999000000003', parent_contact_name='Guardian Parallel') for i in range(2)]
        barrier = Barrier(2)

        def enroll(i):
            close_old_connections()
            barrier.wait(timeout=10)
            try:
                services.add_enrollment(actor=admins[i], group_id=group.pk, student=students[i], join_date=today)
                return 'saved'
            except ValidationError:
                return 'full'
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(enroll, range(2))), ['saved', 'full'])
        self.assertEqual(Enrollment.objects.filter(group=group).count(), 1)
