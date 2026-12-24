"""Owner 2026-12-21: one end-to-end walk through the whole centre, as the people who use it would do it."""
import uuid
from datetime import datetime, time, timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from billing.models import Invoice, Payment
from billing.selectors import debtors
from gamification.models import CoinEntry
from .models import Course, Enrollment, Group, LessonSession, Room, SessionRoster, Student


@override_settings(SECURE_SSL_REDIRECT=False)
class CentreJourneyTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='journey-owner', role='SUPERADMIN', must_change_password=False)
        self.admin = User.objects.create_user(username='journey-admin', role='ADMIN', must_change_password=False)
        self.today = timezone.localdate()

    def login(self, user):
        user.refresh_from_db()
        self.client.force_login(user)
        session = self.client.session
        session['account_version'] = user.session_version
        session.save()

    def post(self, url, data, expect=302):
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, expect, getattr(response, 'context', None) and response.context.get('form')
                         and response.context['form'].errors)
        if expect == 302:
            self.assertNotIn('/login/', response.url)
        return response

    def test_from_empty_centre_to_paid_month(self):
        # 1. Admin sets up the centre once: subject, room, teacher account.
        self.login(self.admin)
        self.post('/center/courses/new/', {'name': 'Matematika', 'monthly_price': 400000, 'is_active': 'on'})
        self.post('/center/courses/new/', {'name': 'Ingliz tili', 'monthly_price': 450000, 'is_active': 'on'})
        self.post('/center/rooms/new/', {'name': '101-xona', 'capacity': 12, 'is_active': 'on'})
        self.post('/center/rooms/new/', {'name': '102-xona', 'capacity': 12, 'is_active': 'on'})
        for username, name in [('imrona-ustoz', 'Imrona'), ('doniyor-ustoz', 'Doniyor')]:
            self.post(reverse('staff-create'), {'username': username, 'first_name': name, 'role': 'TEACHER', 'percentage': 40,
                                                'password': 'Vaqtinchalik-parol-2026'})
        math_teacher, english_teacher = User.objects.get(username='imrona-ustoz'), User.objects.get(username='doniyor-ustoz')
        self.assertTrue(math_teacher.must_change_password)

        # 2. One form opens a group with its teacher, days, time and room; lessons appear.
        every_day = [str(d) for d in range(7)]
        group_data = {'capacity': 12, 'start_date': self.today, 'planned_weekdays': every_day, 'status': 'active', 'monthly_price': ''}
        self.post(reverse('academics:create', args=['groups']), {**group_data, 'name': 'Matematika 5-sinf',
            'course': Course.objects.get(name='Matematika').pk, 'teacher': math_teacher.pk,
            'room': Room.objects.get(name='101-xona').pk, 'starts_at': '10:00', 'ends_at': '11:00'})
        self.post(reverse('academics:create', args=['groups']), {**group_data, 'name': 'Ingliz tili A1',
            'course': Course.objects.get(name='Ingliz tili').pk, 'teacher': english_teacher.pk,
            'room': Room.objects.get(name='102-xona').pk, 'starts_at': '12:00', 'ends_at': '13:00'})
        math, english = Group.objects.get(name='Matematika 5-sinf'), Group.objects.get(name='Ingliz tili A1')
        self.assertEqual(math.monthly_price, 400000)
        self.assertTrue(math.lessons.filter(local_date=self.today).exists())
        # The same name again is explained, not a crash.
        response = self.post(reverse('academics:create', args=['groups']), {**group_data, 'name': 'matematika 5-SINF',
            'course': math.course_id, 'teacher': english_teacher.pk, 'room': Room.objects.get(name='102-xona').pk,
            'starts_at': '15:00', 'ends_at': '16:00'}, expect=400)
        self.assertIn('Bu nomdagi guruh allaqachon bor.', str(response.context['form'].errors['name']))

        # 3. Students are created straight into their group; one studies both subjects.
        contact = {'status': 'active', 'parent_contact_name': 'Laylo opa', 'parent_contact': '+998 90 111 22 33'}
        morning = timezone.make_aware(datetime.combine(self.today, time(8)))
        with patch('academics.services._tashkent_now', return_value=morning):
            for name in ('Islom Karimov', 'Marxamat Aliyeva'):
                self.post(reverse('academics:create', args=['students']), {**contact, 'full_name': name, 'group': math.pk})
            self.post(reverse('academics:create', args=['students']), {**contact, 'full_name': 'Ibrohim Tursunov', 'group': english.pk})
            islom = Student.objects.get(full_name='Islom Karimov')
            self.post(reverse('academics:relation-add', args=[english.pk, 'enrollments']),
                      {'student': islom.pk, 'join_date': self.today})
        self.assertEqual(sorted(Student.objects.values_list('internal_code', flat=True)), ['SLC-00001', 'SLC-00002', 'SLC-00003'])
        self.assertEqual(Enrollment.objects.filter(student=islom).count(), 2)
        today_math = math.lessons.get(local_date=self.today)
        self.assertEqual(today_math.roster.count(), 2)

        self.client.get('/')  # the admin's own browser shows (and clears) its 'saved' notices
        # 4. Teacher signs in (password change first), marks attendance and gives coins.
        self.login(math_teacher)
        self.assertRedirects(self.client.get('/'), reverse('password-change'), fetch_redirect_response=False)
        User.objects.filter(pk=math_teacher.pk).update(must_change_password=False)
        url = reverse('academics:teaching-group', args=[math.pk])
        page = self.client.get(url)
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, 'Ibrohim Tursunov')  # another group's student stays private
        marks = {str(r.student_id): 'present' for r in today_math.roster.all()}
        marks[str(Student.objects.get(full_name='Marxamat Aliyeva').pk)] = 'absent'
        self.post(url, {'action': 'attendance', 'lesson_id': today_math.pk, 'expected_version': today_math.version, **marks})
        self.assertEqual(SessionRoster.objects.filter(session=today_math, mark='present').count(), 1)
        for amount in (5, -2):
            self.post(url, {'action': 'coin', 'student_id': islom.pk, 'amount': amount, 'key': str(uuid.uuid4())})
        rows = {row['id']: row for row in self.client.get(url).context['rows']}
        self.assertEqual(rows[str(islom.pk)]['today_coin'], 3)
        self.assertEqual(sum(CoinEntry.objects.filter(wallet_id=islom.pk).values_list('amount', flat=True)), 3)
        # Other pages a teacher uses open fine.
        for path in ('/', '/profile/', reverse('academics:lessons')):
            self.assertEqual(self.client.get(path).status_code, 200, path)

        # 5. Admin bills the month, takes part of the money; the rest shows as debt.
        self.login(self.admin)
        month = self.today.replace(day=1)
        for enrollment in Enrollment.objects.filter(student=islom):
            preview = self.post(reverse('billing:issue'), {'enrollment_id': enrollment.pk, 'month': month}, expect=200)
            self.post(reverse('billing:issue'), {'preview_token': preview.context['token']})
        self.assertEqual(Invoice.objects.filter(enrollment__student=islom).count(), 2)
        math_invoice = Invoice.objects.get(enrollment__student=islom, enrollment__group=math)
        self.post(reverse('billing:payment-create'), {'student_id': islom.pk, 'amount': 300000, 'method': 'cash',
            'received_at': timezone.localtime().strftime('%Y-%m-%dT%H:%M'), 'invoice_id': math_invoice.pk,
            'key': str(uuid.uuid4())})
        self.assertEqual(Payment.objects.filter(student=islom).count(), 1)
        row = next(r for r in debtors() if r['student'].pk == islom.pk)
        self.assertEqual(sorted(row['groups']), ['Ingliz tili A1', 'Matematika 5-sinf'])
        self.assertGreater(row['debt'], 0)
        for path in ('/', reverse('billing:index'), reverse('billing:debtors'), '/coins/', '/settings/'):
            self.assertEqual(self.client.get(path).status_code, 200, path)

        # 6. Owner watches: dashboard, report, debtors, history — and cannot take payments.
        self.login(self.owner)
        for path in ('/', '/reports/', reverse('billing:debtors'), reverse('academics:audit'),
                     reverse('academics:detail', args=['groups', math.pk])):
            self.assertEqual(self.client.get(path).status_code, 200, path)
        self.assertNotContains(self.client.get(reverse('billing:debtors')), reverse('billing:payment-create'))
        self.assertFalse(LessonSession.objects.filter(local_date__lt=self.today - timedelta(days=1)).exists())
