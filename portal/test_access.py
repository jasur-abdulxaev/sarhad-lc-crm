"""Simple logins and first passwords (D70)."""
from unittest.mock import patch

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from academics.models import Enrollment, Student
from academics.tests import DataMixin
from . import services
from .models import StudentAccess

IP = '10.0.0.1'


@override_settings(SECURE_SSL_REDIRECT=False)
class AccessTests(DataMixin, TestCase):
    def setUp(self):
        Student.objects.filter(pk=self.student.pk).update(internal_code='SLC-00012')
        self.student.refresh_from_db()
        self.friend = Student.objects.create(full_name='Laylo Namuna', internal_code='SLC-00013')
        Enrollment.objects.create(group=self.group, student=self.friend, join_date=self.today)
        self.url = reverse('portal:group-access', args=[self.group.pk])

    def enter(self, login, password):
        return self.client.post(reverse('portal:login'), {'code': login, 'password': password})

    def test_login_and_password_are_simple_but_not_each_others(self):
        self.assertEqual(services.login_of(self.student), 'student0012')
        self.assertEqual(services.login_of(Student(internal_code='SLC-12345')), 'student12345')
        self.assertEqual(services.login_of(Student(internal_code='ALI-7')), 'ALI-7')
        for typed in ('student0012', ' Student12', 'STUDENT 0012', 'slc-00012', 'student00012'):
            self.assertEqual(services.code_of(typed), 'SLC-00012')
        self.assertEqual(services.code_of('ali-7'), 'ALI-7')
        with patch.object(services.secrets.SystemRandom, 'sample', return_value=[12, 1111, 4827]):  # its own number and 1111 are skipped
            self.assertEqual(services.give_access(actor=self.admin, student_id=self.student.pk)[1], 'sarhad4827')

    def test_no_two_pupils_hold_the_same_password(self):
        third = Student.objects.create(full_name='Islom Namuna', internal_code='SLC-00014')
        with patch.object(services.secrets.SystemRandom, 'sample', return_value=[4827, 5075, 6339]):
            def give(student):
                return services.give_access(actor=self.admin, student_id=student.pk)[1]
            self.assertEqual([give(self.student), give(self.friend)], ['sarhad4827', 'sarhad5075'])
            self.assertEqual(give(self.student), 'sarhad6339')  # a reset is a different one too
            self.assertEqual(give(third), 'sarhad4827')  # nobody holds it any more
            with self.assertRaisesMessage(ValidationError, 'Bo‘sh parol qolmadi'):
                give(Student.objects.create(full_name='Doniyor Namuna', internal_code='SLC-00015'))
            services.change_password(student=self.friend, old='sarhad5075', new='olma2026', ip=IP)
            self.assertIsNone(StudentAccess.objects.get(pk=self.friend.pk).given_mark)
        for row in StudentAccess.objects.all():
            self.assertNotIn('sarhad', f'{row.password}{row.given_mark}')
        # A pupil cannot take a password of the centre's kind, which could be someone else's.
        with self.assertRaisesMessage(ValidationError, 'boshqa parol'):
            services.change_password(student=self.friend, old='olma2026', new='Sarhad6339', ip=IP)

    def test_pupil_enters_with_any_spelling_of_the_same_login(self):
        _, password = services.give_access(actor=self.admin, student_id=self.student.pk)
        for login, typed in (('student0012', password), ('Student12', password.capitalize()), ('SLC-00012', f' {password} ')):
            self.assertRedirects(self.enter(login, typed), reverse('portal:home'), msg_prefix=login)
            self.client.cookies.clear()
        self.assertContains(self.enter('student0013', password), 'Login yoki parol')

    def test_spellings_share_one_limit_of_wrong_guesses(self):
        services.give_access(actor=self.admin, student_id=self.student.pk)
        for login in ('student0012', 'student12', 'SLC-00012', 'student 12', 'student00012'):
            self.assertEqual(self.enter(login, 'xato').status_code, 200)
        self.assertEqual(self.enter('Student0012', 'xato').status_code, 429)

    def test_whole_group_at_once_leaves_passwords_in_use_alone(self):
        _, old = services.give_access(actor=self.admin, student_id=self.student.pk)
        Enrollment.objects.create(group=self.group, student=Student.objects.create(full_name='Ketgan', internal_code='SLC-00014',
            status='left'), join_date=self.today)
        self.login_as(self.admin)
        self.assertContains(self.client.get(reverse('academics:detail', args=['groups', self.group.pk])), self.url)
        self.assertContains(self.client.get(self.url), '1 ta parol yaratish')
        page = self.client.post(self.url)
        [card] = page.context['cards']
        self.assertEqual((card['student'], card['login']), (self.friend, 'student0013'))
        self.assertContains(page, card['password'])
        self.assertIn('no-store', page['Cache-Control'])
        again = self.client.post(self.url)  # a refreshed page changes nothing
        self.assertEqual(again.context['cards'], [])
        self.assertContains(again, 'Hammaning paroli bor')
        for login, password in (('student0012', old), ('student0013', card['password'])):
            self.assertTrue(services.sign_in(code=login, password=password, ip=IP)[0])
        self.assertFalse(StudentAccess.objects.filter(student__internal_code='SLC-00014').exists())

    def test_teachers_do_not_give_passwords(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url).status_code, 403)
        self.assertRaises(PermissionDenied, services.give_group_access, actor=self.teacher, group=self.group)

    def test_pupil_changes_the_password_and_stays_in(self):
        _, first = services.give_access(actor=self.admin, student_id=self.student.pk)
        url = reverse('portal:password')
        self.assertEqual(self.client.get(url).status_code, 302)
        self.enter('student0012', first)
        other_phone = self.client_class()
        other_phone.post(reverse('portal:login'), {'code': 'student0012', 'password': first})
        self.assertContains(self.client.get(reverse('portal:profile')), url)
        self.assertContains(self.client.post(url, {'old': 'xato', 'new': 'olma2026'}), 'Hozirgi parol noto‘g‘ri')
        for bad, text in (('abc', 'kamida 6'), ('111111', 'har xil'), ('student0012', 'o‘xshamasin'), ('Sarhad0012', 'boshqa parol'), (first, 'boshqacha')):
            self.assertContains(self.client.post(url, {'old': first, 'new': bad}), text)
        self.assertRedirects(self.client.post(url, {'old': first, 'new': 'olma2026'}), reverse('portal:profile'))
        self.assertEqual(other_phone.get(reverse('portal:profile')).status_code, 302)
        self.assertIsNone(services.sign_in(code='student0012', password=first, ip=IP)[0])
        self.assertTrue(services.sign_in(code='student0012', password='olma2026', ip=IP)[0])

    def test_guessing_through_the_change_page_is_limited_too(self):
        services.give_access(actor=self.admin, student_id=self.student.pk)
        for _ in range(5):
            self.assertEqual(services.change_password(student=self.student, old='xato', new='olma2026', ip=IP), (None, False))
        self.assertEqual(services.change_password(student=self.student, old='xato', new='olma2026', ip=IP), (None, True))
        self.assertRaises(ValidationError, services.change_password, student=self.student, old='xato', new='', ip=IP)
