"""Management sees which guests are worth the first call."""
from datetime import timedelta

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from academics.lessons import tashkent_today
from academics.models import Course
from academics.tests import DataMixin

from .models import Player, Round


class GuestActivityTests(DataMixin, TestCase):
    def guest(self, name, ago, *rounds):
        today = tashkent_today()
        player = Player.objects.create(name=name, phone='+998 90 123 45 67', age=4, gender='m', seen_on=today - timedelta(days=ago))
        for course, kind, xp, days, grade in rounds:
            Round.objects.create(player=player, course=course, kind=kind, xp=xp, day=today - timedelta(days=days), grade=grade,
                finished_at=timezone.now())
        return player

    def rows(self, **query):
        return list(self.client.get(reverse('portal:leads'), {'show': 'guests', **query}).context['page'].object_list)

    def test_the_most_active_guest_is_first_with_subject_and_level(self):
        history = Course.objects.create(name='Tarix')
        self.guest('Islom', 0, (self.course, 'practice', 90, 30, None))
        active = self.guest('Imrona', 1, (history, 'level', 0, 0, 3), (history, 'sprint', 20, 0, 5), (self.course, 'practice', 10, 0, None))
        Round.objects.create(player=active, course=history, kind='practice', xp=99, day=tashkent_today())  # not finished: does not count
        self.guest('Doniyor', 9)
        self.login_as(self.admin)
        first, second, third = self.rows()
        self.assertEqual([first.name, second.name, third.name], ['Imrona', 'Islom', 'Doniyor'])
        self.assertEqual((first.week, first.xp, first.played, first.subject, first.level, first.seen), (30, 30, 3, 'Tarix', 'O‘rta+', 'Kecha'))
        self.assertEqual((second.week, second.xp, second.subject, second.level, second.seen), (0, 90, self.course.name, '', 'Bugun'))
        self.assertEqual((third.xp, third.subject, third.seen), (0, '', '9 kun oldin'))
        self.assertEqual(self.rows(sort='new')[0].name, 'Doniyor')

    def test_more_guests_need_no_more_queries(self):
        self.guest('Laylo', 0, (self.course, 'practice', 5, 0, None))
        self.login_as(self.admin)
        self.rows()
        with CaptureQueriesContext(connection) as before:
            self.rows()
        for name in ('Ibrohim', 'Marxamat'):
            self.guest(name, 0, (self.course, 'practice', 5, 0, None))
        with self.assertNumQueries(len(before)):
            self.rows()
