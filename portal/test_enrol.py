"""A guest becomes a pupil and keeps XP, streak, level and school (D59)."""
from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import AuditEvent, Enrollment, Student

from . import enrol, invites, play, practice
from .models import Invite, Player, Round, School, StudentAccess, TrialRequest
from .test_play import ANSWERS
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class EnrolTests(PortalMixin, TestCase):
    def guest(self, days=3, **extra):
        self.client.cookies.clear()
        self.client.post(reverse('portal:join'), {**ANSWERS, **extra})
        guest = Player.objects.filter(student__isnull=True).latest('created_at')
        for back in range(days):
            Round.objects.create(player=guest, course=self.course, kind='practice', day=self.today - timedelta(days=back), right=8, xp=20,
                finished_at=timezone.now())
        return guest

    def form(self, **extra):
        return {'full_name': 'Laylo Karimova', 'phone': '', 'parent_contact': '+998 90 123 45 67', 'parent_contact_name': 'Karim Karimov',
            'notes': '', 'status': 'active', 'group': self.group.pk, **extra}

    def test_new_pupil_form_keeps_everything(self):
        inviter = Player.objects.create(student=self.student, name=self.student.full_name)
        guest = self.guest(friend=str(inviter.pk))
        Player.objects.filter(pk=guest.pk).update(school=School.objects.create(name='12-maktab', key='12'), telegram_id=77, hidden_at=timezone.now())
        lead = TrialRequest.objects.create(player=guest, course=self.course, group=self.group)
        phone = self.client.cookies['sarhad_guest'].value
        self.login_as(self.admin)
        url = reverse('academics:create', args=['students']) + f'?player={guest.pk}'
        answer = self.client.post(reverse('portal:lead-decide', args=[lead.pk]), {'status': 'joined'})
        self.assertRedirects(answer, url)
        lead.refresh_from_db()
        self.assertEqual(lead.status, 'new')  # nothing is a pupil before the form is saved
        page = self.client.get(url)
        self.assertContains(page, '60 XP')
        self.assertEqual((page.context['form'].initial['full_name'], page.context['form'].initial['group']), ('Laylo', self.group))
        self.assertContains(self.client.get(reverse('portal:leads')), f'?player={guest.pk}')

        self.assertEqual(self.client.post(url, self.form(full_name='')).status_code, 400)
        guest.refresh_from_db()
        self.assertIsNone(guest.student_id)
        student = Student.objects.get(pk=self.client.post(url, self.form()).url.rstrip('/').rsplit('/', 1)[1])
        guest.refresh_from_db()
        lead.refresh_from_db()
        self.assertEqual((guest.student, guest.name, guest.telegram_id, guest.hidden_at), (student, 'Laylo Karimova', None, None))
        self.assertEqual((guest.school.name, lead.status, lead.handled_by), ('12-maktab', 'joined', self.admin))
        self.assertEqual((practice.total_xp(student), practice.streak(student)['current']), (60, 3))
        self.assertEqual(practice.level_in(student, self.course), 2)
        self.assertTrue(Enrollment.objects.filter(student=student, group=self.group).exists())
        self.assertTrue(AuditEvent.objects.filter(action='guest.enrolled', entity_id=student.pk).exists())
        row = Invite.objects.get(friend=guest)
        self.assertEqual(invites.with_matches([row])[0].matches, [student])
        self.assertEqual(self.client.get(url).status_code, 404)  # only once

        # The phone of the former guest asks for the ID, and lets another person start.
        self.client.cookies.clear()
        self.client.cookies['sarhad_guest'] = phone
        for name in ('home', 'join', 'practice'):
            self.assertRedirects(self.client.get(reverse(f'portal:{name}'), follow=True), reverse('portal:login'))
        self.assertContains(self.client.get(reverse('portal:login')), 'Tabriklaymiz')
        self.assertContains(self.client.get(reverse('portal:join') + '?new=1'), 'Keling, tanishamiz')

    def test_pupil_who_already_plays_gets_the_guests_results(self):
        Student.objects.filter(pk=self.student.pk).update(full_name='Karimova Laylo', parent_contact='+998901234567')
        own = Player.objects.create(student=self.student, name='x')
        guest = self.guest()
        lead = TrialRequest.objects.create(player=guest, course=self.course)
        self.login_as(self.admin)
        for show in ('open', 'guests'):
            self.assertContains(self.client.get(reverse('portal:leads') + f'?show={show}'), 'Bog‘lash')
        self.client.post(reverse('portal:player-join', args=[guest.pk]), {'student': self.student.pk})
        self.assertFalse(Player.objects.filter(pk=guest.pk).exists())
        self.assertEqual((practice.total_xp(self.student), own.rounds.count()), (60, 3))
        lead.refresh_from_db()
        self.assertEqual((lead.player, lead.status), (own, 'joined'))

    def test_brother_is_not_matched_and_a_link_happens_once(self):
        Student.objects.filter(pk=self.student.pk).update(full_name='Karimov Islom', parent_contact='+998901234567')
        self.student.refresh_from_db()
        guest = self.guest()
        self.assertFalse(enrol.same_person(guest, self.student))
        enrol.link(actor=self.admin, guest_id=guest.pk, student=self.student)
        with self.assertRaises(ValidationError):
            enrol.link(actor=self.admin, guest_id=guest.pk, student=self.student)
        with self.assertRaises(PermissionDenied):
            enrol.link(actor=self.teacher, guest_id=self.guest().pk, student=self.student)

    def test_two_invitations_are_never_merged(self):
        inviter = Player.objects.create(student=self.student, name='x')
        first, second = self.guest(friend=str(inviter.pk)), self.guest(friend=str(inviter.pk))
        student = Student.objects.create(internal_code='SLC-90009', full_name='Laylo Karimova', parent_contact='+998901234567', parent_contact_name='K')
        enrol.link(actor=self.admin, guest_id=first.pk, student=student)
        with self.assertRaises(ValidationError):
            enrol.link(actor=self.admin, guest_id=second.pk, student=student)
        self.assertEqual((Invite.objects.count(), second.rounds.count()), (2, 3))

    def test_signing_in_on_the_guests_phone_joins_the_two(self):
        from .services import give_access
        Student.objects.filter(pk=self.student.pk).update(full_name='Karimova Laylo', parent_contact='+998901234567', left_on=None)
        _, password = give_access(actor=self.admin, student_id=self.student.pk)
        guest = self.guest()
        code = Student.objects.get(pk=self.student.pk).internal_code
        self.client.post(reverse('portal:login'), {'code': code, 'password': password})
        guest.refresh_from_db()
        self.assertEqual((guest.student, play.total_xp(guest)), (self.student, 60))
        self.assertTrue(StudentAccess.objects.filter(student=self.student).exists())
