"""A guest who has not opened the app for a year is deleted; everybody else stays (D61)."""
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import enrol
from .models import Invite, Player, Round, TrialRequest
from .test_play import ANSWERS
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class ForgetTests(PortalMixin, TestCase):
    def guest(self, name, days):
        """A guest who was last here so many days ago; None is one from before the day was written down."""
        seen = None if days is None else self.today - timedelta(days=days)
        return Player.objects.create(name=name, phone='+998901234567', age=3, gender='q', seen_on=seen)

    def run_job(self):
        out = StringIO()
        call_command('forget_guests', stdout=out)
        return out.getvalue().strip()

    def test_only_a_year_of_silence_deletes(self):
        self.guest('Islom', None)
        gone, recent, long_unknown = self.guest('Imrona', 367), self.guest('Laylo', 364), self.guest('Doniyor', None)
        long_ago = timezone.now() - timedelta(days=400)
        Player.objects.filter(pk__in=[gone.pk, recent.pk, long_unknown.pk]).update(created_at=long_ago)
        played = self.guest('Ibrohim', None)
        Player.objects.filter(pk=played.pk).update(created_at=long_ago)
        for player, days in ((gone, 370), (played, 5)):
            Round.objects.create(player=player, course=self.course, kind='practice', day=self.today - timedelta(days=days), xp=20)
        inviter = self.student
        TrialRequest.objects.create(player=gone, course=self.course)
        Invite.objects.create(friend=gone, inviter=inviter, amount=100)
        self.assertEqual(self.run_job(), 'forgotten_guests=2')
        self.assertEqual(set(Player.objects.values_list('name', flat=True)), {'Laylo', 'Islom', 'Ibrohim'})
        self.assertEqual((Round.objects.count(), TrialRequest.objects.count(), Invite.objects.count()), (1, 0, 0))
        self.assertEqual(self.run_job(), 'forgotten_guests=0')

    def test_pupils_and_paid_invites_stay(self):
        pupil, paid = self.guest('Marxamat', 900), self.guest('Laylo', 900)
        enrol.link(guest_id=pupil.pk, student=self.student)
        self.student.status = 'left'
        self.student.save()
        Invite.objects.create(friend=paid, inviter=self.student, amount=100, paid_at=timezone.now(), paid_by=self.admin)
        self.assertEqual(self.run_job(), 'forgotten_guests=0')
        self.assertEqual(Player.objects.count(), 2)

    def test_opening_the_app_counts_without_playing(self):
        self.client.cookies.clear()
        self.client.post(reverse('portal:join'), ANSWERS)
        guest = Player.objects.get(student__isnull=True)
        self.assertEqual(guest.seen_on, self.today)
        for name in ('home', 'practice', 'profile'):
            Player.objects.filter(pk=guest.pk).update(seen_on=self.today - timedelta(days=300))
            page = self.client.get(reverse(f'portal:{name}'))
            self.assertEqual(page.status_code, 200)
            self.assertIn('sarhad_guest', page.cookies)  # the phone's year starts again
            guest.refresh_from_db()
            self.assertEqual(guest.seen_on, self.today)
            self.assertNotIn('sarhad_guest', self.client.get(reverse(f'portal:{name}')).cookies)
        self.assertEqual(self.run_job(), 'forgotten_guests=0')
