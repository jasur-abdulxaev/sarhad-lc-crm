"""One month's bills for everybody (D69). It is Friday, 1 January 2027 unless a test says otherwise."""
from datetime import date, datetime, time
from uuid import uuid4
from zoneinfo import ZoneInfo
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from academics.lessons import create_schedules
from academics.models import Enrollment, Group, LessonSession, Room, SessionRoster, Student
from academics.services import Conflict, add_assignment, archive_record, close_period, save_record
from academics.tests import DataMixin
from . import monthly, services
from .models import BillingTerms, Invoice, Payment
from .selectors import debtors, open_payments

JANUARY = date(2027, 1, 1)


@override_settings(SECURE_SSL_REDIRECT=False)
class MonthlyTests(DataMixin, TestCase):
    def setUp(self):
        Enrollment.objects.all().delete()
        self.at(1, 1, 2027)
        self.math = self.new_group('Matematika 6', time(9))
        self.url = reverse('billing:month')

    def clock(self, day, month, year):
        return patch('django.utils.timezone.now', return_value=datetime(year, month, day, 12, tzinfo=ZoneInfo('Asia/Tashkent')))

    def at(self, *day):
        clock = self.clock(*day)
        clock.start()
        self.addCleanup(clock.stop)

    def new_group(self, name, starts, begins=date(2026, 12, 28), ends=date(2027, 3, 31)):
        # Monday, Wednesday, Friday: 13 lessons in January 2027.
        group = Group.objects.create(name=name, course=self.course, capacity=9, start_date=date(2026, 9, 1),
            monthly_price=650000, status='active', planned_weekdays=[0, 2, 4])
        add_assignment(actor=self.admin, group_id=group.pk, teacher=self.teacher, start_date=date(2026, 9, 1))
        room = Room.objects.get_or_create(name='1-xona', defaults={'capacity': 9})[0]
        with self.clock(28, 12, 2026):
            create_schedules(actor=self.admin, weekdays=[0, 2, 4], group_id=group.pk, start_date=begins, end_date=ends,
                starts_at=starts, ends_at=starts.replace(hour=starts.hour + 1), room_id=room.pk)
        return group

    def pupil(self, name, group=None, join=date(2026, 12, 28), **fields):
        student, _ = Student.objects.get_or_create(full_name=name, defaults={'internal_code': name})
        return Enrollment.objects.create(group=group or self.math, student=student, join_date=join, **fields)

    def pay(self, enrollment, amount, day=29):
        return services.receive_payment(actor=self.admin, student_id=enrollment.student_id, amount=amount, method='cash',
            received_at=datetime(2026, 12, day, 12, tzinfo=ZoneInfo('Asia/Tashkent')), key=uuid4())

    def issue(self, month=JANUARY):
        due = monthly.due_day(month, monthly.timezone.localdate())
        return monthly.issue(actor=self.admin, month=month, shown=monthly.mark(month, due, monthly.collect(month)[0]))

    def nets(self):
        return dict(Invoice.objects.values_list('enrollment__student__full_name', 'net'))

    def test_everybody_gets_what_one_by_one_would_give(self):
        self.pupil('Imrona')
        self.pupil('Laylo', price_override=520000)
        self.pupil('Islom', join=date(2027, 1, 20))
        self.pupil('Doniyor', leave_date=date(2027, 1, 8))
        terms = self.pupil('Ibrohim')
        services.create_terms(actor=self.admin, enrollment_id=terms.pk, start_month=JANUARY, end_month=JANUARY, monthly_price=650000,
            discount_kind='percent', discount_value=10, reason='Aka-uka', key=uuid4())
        frozen = self.pupil('Marxamat')
        services.freeze_enrollment(actor=self.admin, enrollment_id=frozen.pk, start_date=JANUARY, end_date=date(2027, 1, 31),
            reason='Safar', key=uuid4())
        self.pupil('Pulsiz', price_override=0)
        self.pupil('Eski', leave_date=date(2026, 12, 30))
        self.assertEqual(sorted(row['student'].full_name for row in monthly.collect(JANUARY)[1]), ['Marxamat', 'Pulsiz'])
        self.assertEqual(self.issue(), 5)
        self.assertEqual(self.nets(), {'Imrona': 650000, 'Laylo': 520000, 'Islom': 250000, 'Doniyor': 200000, 'Ibrohim': 585000})
        self.assertEqual(set(Invoice.objects.values_list('billing_month', 'due_date')), {(JANUARY, JANUARY)})
        # A pupil who joins later is the only one billed the next time.
        self.pupil('Yangi', join=date(2027, 1, 27))
        self.assertEqual(self.issue(), 1)
        self.assertEqual(self.nets()['Yangi'], 100000)
        self.assertRaises(Conflict, self.issue)

    def test_next_month_ahead_of_time_is_not_a_debt_yet(self):
        self.at(28, 12, 2026)
        self.pupil('Imrona')
        self.issue()
        self.assertEqual((Invoice.objects.get().due_date, debtors()), (JANUARY, []))
        self.at(1, 1, 2027)
        self.assertEqual([row['debt'] for row in debtors()], [650000])

    def test_money_paid_ahead_covers_the_pupils_own_bills(self):
        english = self.new_group('Ingliz tili', time(11))
        both, other = self.pupil('Imrona'), self.pupil('Laylo')
        self.pupil('Imrona', group=english)
        second, first = self.pay(both, 800000, day=30), self.pay(both, 700000)
        services.refund_payment(actor=self.admin, payment_id=second.pk, amount=100000, reason='Qaytim', key=uuid4(),
            paid_at=datetime(2026, 12, 31, 12, tzinfo=ZoneInfo('Asia/Tashkent')))
        self.issue()
        self.assertEqual([row['debt'] for row in debtors()], [650000])  # only Laylo owes
        self.assertEqual(debtors()[0]['student'], other.student)
        self.assertEqual([services.available(Payment.objects.get(pk=item.pk)) for item in (first, second)], [0, 100000])
        self.assertEqual(open_payments([both.student_id, other.student_id]), {both.student_id: [(second.pk, 100000)]})

    def test_what_needs_a_person_waits_and_the_rest_goes_on(self):
        self.pupil('Imrona')
        self.pupil('Jadvalsiz', group=Group.objects.create(name='Tarix', course=self.course, capacity=5, start_date=date(2026, 9, 1),
            monthly_price=600000, status='active'))
        self.pupil('Tugaydi', group=self.new_group('Qisqa', time(13), ends=date(2027, 1, 15)))
        free = self.new_group('Narxsiz', time(15))
        Group.objects.filter(pk=free.pk).update(monthly_price=0)
        self.pupil('Narxi yo‘q', group=free)
        for name, status in (('Tanaffusda', 'paused'), ('Ketgan', 'left')):
            Student.objects.filter(pk=self.pupil(name).student_id).update(status=status)
        held = {row['student'].full_name: row['reason'] for row in monthly.collect(JANUARY)[2]}
        for name, text in (('Jadvalsiz', 'jadvali tuzilmagan'), ('Tugaydi', '15.01.2027 da tugaydi'), ('Narxi yo‘q', 'narxi yozilmagan'),
                ('Tanaffusda', 'muzlatish'), ('Ketgan', 'chiqqan sanasini')):
            self.assertIn(text, held.pop(name))
        self.assertEqual(held, {})
        self.login_as(self.admin)
        self.assertContains(self.client.get(self.url), 'Bu oyga dars jadvali tuzilmagan.')
        self.assertEqual(self.issue(), 1)
        self.assertEqual(self.nets(), {'Imrona': 650000})

    def test_a_timetable_entered_in_the_middle_of_the_month_is_not_a_full_price(self):
        late = self.new_group('Ingliz tili', time(11), begins=date(2027, 1, 20))
        self.pupil('Imrona', group=late, join=date(2026, 12, 1))
        [row] = monthly.collect(JANUARY)[0]
        self.assertEqual((row['net'], row['lessons'], row['of']), (250000, 5, 13))
        self.issue()
        self.assertEqual((self.nets(), BillingTerms.objects.get().monthly_price), ({'Imrona': 250000}, 250000))
        self.assertEqual(Invoice.objects.get().calculation['net'], 250000)

    def test_page_shows_then_saves_exactly_that(self):
        first = self.pupil('<b>Imrona</b>')
        self.login_as(self.admin)
        self.assertContains(self.client.get(reverse('billing:index') + '?tab=invoices'), self.url)
        shown = self.client.get(self.url)
        self.assertContains(shown, '&lt;b&gt;Imrona')
        self.assertContains(shown, '1 ta hisobni chiqarish')
        self.assertFalse(Invoice.objects.exists())
        data = {'month': '2027-01-01', 'shown': shown.context['mark']}
        Enrollment.objects.filter(pk=first.pk).update(price_override=100000)
        self.assertContains(self.client.post(self.url, data), 'qayta ko‘rib', status_code=409)
        self.assertFalse(Invoice.objects.exists())
        data['shown'] = self.client.get(self.url).context['mark']
        self.assertRedirects(self.client.post(self.url, data), reverse('billing:index') + '?tab=invoices')
        self.assertEqual(self.client.post(self.url, data).status_code, 409)  # a second press
        self.assertEqual(Invoice.objects.count(), 1)
        self.assertContains(self.client.get(self.url), 'hamma hisob chiqarilgan')
        for odd in ('2020-01-01', 'x', '2027-01-05'):
            self.assertEqual(self.client.get(self.url, {'month': odd}).context['month'], JANUARY)
        self.assertEqual(monthly.months(date(2027, 1, 31)), (date(2026, 12, 1), JANUARY, date(2027, 2, 1)))

    def test_one_failure_saves_nobody(self):
        self.pupil('Imrona')
        self.pupil('Laylo')
        real = monthly.invoicing.issue_invoice

        def breaks_on_the_second(**kwargs):
            if Invoice.objects.exists():
                raise Conflict('Sinov')
            return real(**kwargs)
        with patch.object(monthly.invoicing, 'issue_invoice', side_effect=breaks_on_the_second):
            self.assertRaises(Conflict, self.issue)
        self.assertFalse(Invoice.objects.exists())

    def test_teachers_have_no_billing(self):
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, {'month': '2027-01-01'}).status_code, 403)

    def leave(self, enrollment, status='left'):
        student = enrollment.student
        return archive_record(actor=self.admin, model=Student, pk=student.pk, expected_version=student.version, reason='Ko‘chib ketdi',
            status=status).bills

    def test_a_pupil_who_left_owes_only_the_lessons_until_that_day(self):
        laylo, islom = self.pupil('Laylo'), self.pupil('Islom')
        self.issue()
        services.receive_payment(actor=self.admin, student_id=laylo.student_id, amount=650000, method='cash',
            received_at=monthly.timezone.now(), key=uuid4(), invoice_id=laylo.invoice_set.get().pk)
        self.at(8, 1, 2027)
        self.issue(date(2027, 2, 1))  # the next month was billed ahead of time
        self.login_as(self.admin)
        page = self.client.post(reverse('academics:left', args=[islom.student_id]),
            {'reason': 'Ko‘chib ketdi', 'expected_version': islom.student.version}, follow=True)
        self.assertContains(page, '650 000 → 200 000 so‘m')
        self.assertContains(page, '650 000 → 0 so‘m')
        islom.refresh_from_db()
        self.assertEqual((islom.leave_date, islom.student.status), (date(2027, 1, 8), 'left'))
        self.assertFalse(SessionRoster.objects.filter(student=islom.student_id, session__local_date__gt=date(2027, 1, 8)).exists())
        self.assertEqual([row[2] for row in self.leave(laylo)], [200000, 0])
        # Money above the four lessons is the pupil's own again.
        self.assertEqual([left for _, left in open_payments([laylo.student_id])[laylo.student_id]], [450000])
        self.assertEqual({row['student'].full_name: row['debt'] for row in debtors()}, {'Islom': 200000})

    def test_leaving_one_group_lowers_its_bill_only(self):
        other = self.new_group('Ingliz tili', time(11))
        first, second = self.pupil('Imrona'), self.pupil('Imrona', other)
        self.issue()
        self.at(8, 1, 2027)
        close_period(actor=self.admin, model=Enrollment, pk=first.pk, end_date=date(2027, 1, 8), expected_version=first.version, reason='Fan almashdi')
        self.assertEqual([services.invoice_state(row.invoice_set.get())['debt'] for row in (first, second)], [200000, 650000])

    def test_a_bill_changed_by_hand_waits_for_a_person(self):
        row = self.pupil('Marxamat')
        self.issue()
        services.adjust_invoice(actor=self.admin, invoice_id=row.invoice_set.get().pk, amount=-50000, reason='Kelishuv', key=uuid4())
        self.at(8, 1, 2027)
        self.assertEqual([(before, after) for _, before, after in self.leave(row)], [(600000, None)])
        self.assertEqual(services.invoice_state(row.invoice_set.get())['debt'], 600000)

    def test_a_closed_group_gets_no_more_lessons_or_bills(self):
        here, later = self.pupil('Doniyor'), self.pupil('Ibrohim', join=date(2027, 1, 20))
        self.at(8, 1, 2027)
        save_record(actor=self.admin, model=Group, pk=self.math.pk, expected_version=self.math.version, data={'status': 'completed'})
        self.assertFalse(LessonSession.objects.filter(group=self.math, status='scheduled', local_date__gt=date(2027, 1, 8)).exists())
        self.assertFalse(Enrollment.objects.filter(pk=later.pk).exists())
        here.refresh_from_db()
        self.assertEqual(here.leave_date, date(2027, 1, 8))
        self.assertEqual(monthly.collect(date(2027, 2, 1)), ([], [], []))
        self.issue()
        self.assertEqual(self.nets(), {'Doniyor': 200000})
        self.new_group('Yangi guruh', time(9), begins=date(2027, 1, 9))  # the room and the teacher are free again

    def test_a_group_closed_before_this_rule_is_not_billed(self):
        self.pupil('Doniyor')
        Group.objects.filter(pk=self.math.pk).update(status='archived')
        self.assertEqual(monthly.collect(JANUARY), ([], [], []))
