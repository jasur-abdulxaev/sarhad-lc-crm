"""The centre's present pupils from one Excel list (D68). Everything happens on Monday, 28 December 2026."""
from datetime import date, datetime, time
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.test import TestCase, override_settings
from django.urls import reverse

from academics.lessons import create_schedules
from academics.models import AuditEvent, Enrollment, Group, Room, SessionRoster, Student
from academics.services import add_assignment
from academics.tests import DataMixin
from . import bulk
from .models import BillingTerms, EnrollmentFreeze, Invoice, Payment
from .selectors import debtors, payment_marks

NOON = datetime(2026, 12, 28, 7, tzinfo=ZoneInfo('Asia/Tashkent'))


def row(name='Imrona Namuna', group='Matematika 6', parent='Laylo Namuna', phone='901234567', price='650 000', paid='19.01.2027'):
    return '\t'.join((name, group, parent, phone, price, paid))


@override_settings(SECURE_SSL_REDIRECT=False)
class BulkTests(DataMixin, TestCase):
    def setUp(self):
        self.at(NOON)
        self.math = self.new_group('Matematika 6', time(9))
        self.url = reverse('billing:import')

    def at(self, moment):
        clock = patch('django.utils.timezone.now', return_value=moment)
        clock.start()
        self.addCleanup(clock.stop)

    def new_group(self, name, starts, capacity=5):
        # Monday, Wednesday, Friday: 13 lessons in December (2 left) and 13 in January.
        group = Group.objects.create(name=name, course=self.course, capacity=capacity, start_date=date(2026, 9, 1),
            monthly_price=600000, status='active', planned_weekdays=[0, 2, 4])
        add_assignment(actor=self.admin, group_id=group.pk, teacher=self.teacher, start_date=date(2026, 9, 1))
        create_schedules(actor=self.admin, weekdays=[0, 2, 4], group_id=group.pk, start_date=date(2026, 12, 28),
            end_date=date(2027, 3, 31), starts_at=starts, ends_at=starts.replace(hour=starts.hour + 1),
            room_id=Room.objects.get_or_create(name='1-xona', defaults={'capacity': 9})[0].pk)
        return group

    def check(self, *rows):
        found, mark, saved = bulk.enter(actor=self.admin, text='\n'.join(rows))
        self.assertFalse(saved)
        return found, mark

    def save(self, *rows):
        _, mark = self.check(*rows)
        found, _, saved = bulk.enter(actor=self.admin, text='\n'.join(rows), shown=mark)
        self.assertTrue(saved, found)
        return found

    def test_check_shows_the_first_bill_and_keeps_nothing(self):
        before = [model.objects.count() for model in (Student, Enrollment, Invoice, EnrollmentFreeze, BillingTerms, AuditEvent)]
        for paid, due, amount, lessons in (
                ('19.01.2027', date(2027, 1, 20), 250000, (5, 13)),  # the rest of January
                ('31.12.2026', date(2027, 1, 1), 650000, (13, 13)),
                ('29.01.2027', date(2027, 2, 1), 650000, (12, 12)),  # January's last lesson is paid
                ('2026-12-28', date(2026, 12, 29), 50000, (1, 13)),
                ('', date(2026, 12, 28), 100000, (2, 13))):  # December's first 11 lessons were held before the website
            [found], _ = self.check(row(paid=paid))
            self.assertEqual((found['state'], found['due'], found['amount'], (found['lessons'], found['of'])),
                ('new', due, amount, lessons), paid)
            self.assertNotIn('note', found)
        self.assertIn('bugundan boshlanadi', self.check(row(paid='20.12.2026'))[0][0]['note'])
        self.assertEqual(before, [model.objects.count() for model in (Student, Enrollment, Invoice, EnrollmentFreeze, BillingTerms, AuditEvent)])

    def test_saved_pupils_join_lessons_and_owe_nothing_until_the_paid_day(self):
        self.new_group('Ingliz tili', time(11))
        self.save('Ism familiya\tGuruh\tOta-ona ismi', row(), row(group='INGLIZ  TILI', price='', paid='31.12.2026'),
            row(name='Islom G‘aniyev', phone='+998 (91) 234-56-78', price='0', paid=''))
        imrona = Student.objects.get(full_name='Imrona Namuna')
        self.assertEqual((imrona.parent_contact, imrona.enrollments.count()), ('+998 90 123 45 67', 2))
        self.assertTrue(imrona.internal_code.startswith('SLC-'))
        self.assertTrue(SessionRoster.objects.filter(student=imrona, session__group=self.math, session__local_date=date(2026, 12, 28)).exists())
        math, english = imrona.enrollments.get(group=self.math), imrona.enrollments.exclude(group=self.math).get()
        self.assertEqual((math.price_override, english.price_override), (650000, None))
        self.assertEqual(list(Invoice.objects.filter(enrollment=math).values_list('billing_month', 'net', 'due_date')),
            [(date(2027, 1, 1), 250000, date(2027, 1, 20))])
        self.assertEqual(Invoice.objects.get(enrollment=english).net, 600000)
        self.assertFalse(Invoice.objects.filter(enrollment__student__full_name='Islom G‘aniyev').exists())
        self.assertFalse(Payment.objects.exists())  # money received before the website is not invented
        self.assertEqual((debtors(), payment_marks([imrona.pk])), ([], {}))
        self.at(datetime(2027, 1, 20, 7, tzinfo=ZoneInfo('Asia/Tashkent')))
        self.assertEqual([item['debt'] for item in debtors()], [850000])
        self.assertEqual(payment_marks([imrona.pk]), {str(imrona.pk): 'debt'})

    def test_one_mistake_saves_nobody_and_every_mistake_is_named(self):
        Group.objects.filter(pk=self.math.pk).update(capacity=1)
        rows = [row(name='Doniyor Namuna', phone='931112233'), row(), row(group='Matematka 6'), row(name=''), row(phone='salom'),
            row(price='600'), row(price='olti yuz'), row(paid='1/19/2027'), row(paid='19.01.2037'), row(parent=''), row() + '\tortiqcha']
        found, mark = self.check(*rows)
        self.assertEqual(found[0]['state'], 'new')
        for item, text in zip(found[1:], ('sig‘imi', 'Balki «Matematika 6»', 'Ism familiya', 'Telefon', 'to‘liq so‘mda', 'raqam bilan',
                'kun.oy.yil', 'bir yildan', 'Ota-ona ismi', 'ko‘p')):
            self.assertEqual(item['state'], 'error')
            self.assertIn(text, item['error'])
        self.assertFalse(bulk.enter(actor=self.admin, text='\n'.join(rows), shown=mark)[2])
        self.assertFalse(Student.objects.filter(full_name='Doniyor Namuna').exists())

    def test_the_same_list_twice_changes_nothing(self):
        self.save(row())
        [found], mark = self.check(row(name='imrona  namuna', phone='998901234567', price='900000'))
        self.assertEqual(found['state'], 'there')
        self.assertFalse(bulk.enter(actor=self.admin, text=row(), shown=mark)[2])
        self.assertEqual((Student.objects.filter(full_name__iexact='Imrona Namuna').count(), Invoice.objects.count()), (1, 1))
        # The rest of a longer list still goes in.
        self.assertEqual([item['state'] for item in self.save(row(), row(name='Marxamat Namuna'))], ['there', 'new'])

    def test_page_checks_then_saves_only_what_was_shown(self):
        self.login_as(self.admin)
        self.assertContains(self.client.get(reverse('academics:list', args=['students'])), self.url)
        self.assertContains(self.client.get(self.url), 'Qachongacha to‘lagan')
        self.assertContains(self.client.post(self.url, {'text': ' '}), 'Ro‘yxat bo‘sh', status_code=400)
        many = '\n'.join([row()] * (bulk.LIMIT + 1))
        self.assertContains(self.client.post(self.url, {'text': many}), 'bo‘lib kiriting', status_code=400)
        shown = self.client.post(self.url, {'text': row(name='<b>Laylo</b>')})
        self.assertContains(shown, '&lt;b&gt;Laylo')
        self.assertContains(shown, '13 darsdan 5 tasi')
        self.assertFalse(Student.objects.filter(parent_contact_name='Laylo Namuna').exists())
        data = {'text': row(name='<b>Laylo</b>'), 'shown': shown.context['mark']}
        Group.objects.filter(pk=self.math.pk).update(monthly_price=1)
        self.assertRedirects(self.client.post(self.url, data), reverse('academics:list', args=['students']))
        self.assertEqual(Student.objects.filter(parent_contact_name='Laylo Namuna').count(), 1)
        # Another list, or a second press of the button, asks to look again.
        self.assertContains(self.client.post(self.url, data), 'qayta ko‘rib', status_code=409)
        self.assertContains(self.client.post(self.url, {**data, 'text': row(name='Ibrohim Namuna')}), 'qayta ko‘rib', status_code=409)
        self.assertFalse(Student.objects.filter(full_name='Ibrohim Namuna').exists())

    def test_teachers_have_no_import(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, {'text': row()}).status_code, 403)
