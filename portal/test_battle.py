"""Battle of schools (D54)."""
import uuid
from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from academics.models import Student
from gamification.models import CoinEntry
from gamification.services import reverse_award

from . import battle
from .models import DailyQuiz, Player, Round, School
from .test_play import ANSWERS
from .tests import PortalMixin


@override_settings(SECURE_SSL_REDIRECT=False)
class BattleTests(PortalMixin, TestCase):
    def player(self, name, number=None, xp=0, day=None, **extra):
        row = Player.objects.create(name=name, phone='+998 90 123 45 67', age=3, gender='f', **extra)
        if number:
            battle.choose(row, number=str(number))
            row.refresh_from_db()
        if xp:
            self.earn(row, xp, day)
        return row

    def earn(self, player, xp, day=None):
        Round.objects.create(player=player, course=self.course, kind='practice', day=day or battle.tashkent_today(), xp=xp, finished_at=timezone.now())

    def test_one_school_however_it_is_typed(self):
        self.assertEqual({battle.normal(text)[1] for text in ('12', '012', ' 12 maktab', '12-Maktab', '12 - maktab')}, {'12-maktab'})
        first, second = self.player('Laylo', '12'), self.player('Islom', '012')
        self.assertEqual((first.school, School.objects.count()), (second.school, 1))
        for bad in ('', '0', '1234', 'abc', '-5', '١٢'):
            with self.assertRaises(ValidationError, msg=bad):
                battle.choose(self.player('Doniyor'), number=bad)

    def test_sum_ranks_schools_and_small_ones_wait(self):
        for name, number, xp in (('A', 1, 10), ('B', 1, 10), ('C', 1, 10), ('D', 2, 9), ('E', 2, 9), ('F', 2, 9), ('G', 2, 9), ('H', 3, 90), ('I', 3, 5)):
            self.player(name, number, xp)
        me = Player.objects.get(name='H')
        table = battle.table(me.school)
        self.assertEqual([(row['name'], row['score'], row['rank'], row['people']) for row in table['rows']],
            [('2-maktab', 36, 1, 4), ('1-maktab', 30, 2, 3)])
        self.assertEqual((table['mine']['rank'], table['mine']['need'], table['mine']['score']), (None, 1, 95))
        self.assertEqual(battle.table(School.objects.get(key='1-maktab'))['mine']['gap'], 7)
        self.assertEqual([row['score'] for row in battle.heroes(me)], [90, 5])

    def test_new_week_starts_from_zero_and_remembers_the_champion(self):
        start = battle.week()[0]
        for name in 'ABC':
            self.player(name, 1, 10, start)
        with patch('portal.battle.tashkent_today', return_value=start + timedelta(days=7)):
            self.assertEqual(battle.table()['rows'], [])
            self.assertEqual([(row['score'], row['rank']) for row in battle.table(period='all')['rows']], [(30, 1)])  # in all nothing is lost
            self.assertEqual(battle.table(period='last')['podium'][0]['name'], '1-maktab')

    def test_nobody_jumps_to_the_winner(self):
        player = self.player('Laylo', 1, 40)
        with self.assertRaises(ValidationError):
            battle.choose(player, number='2')
        self.assertEqual(battle.choose(player, number='1').name, '1-maktab')
        later = battle.week()[0] + timedelta(days=30)
        with patch('portal.battle.tashkent_today', return_value=later):
            battle.choose(player, number='2')
            player.refresh_from_db()
            self.assertEqual((player.school.name, player.school_since), ('2-maktab', later))
            self.assertEqual(battle.heroes(player), [])  # old XP stays behind
        School.objects.update(hidden_at=timezone.now())
        with self.assertRaises(ValidationError):
            battle.choose(player, number='1')
        self.assertEqual(battle.choose(player, number='3').name, '3-maktab')  # a removed school does not lock

    def test_pupil_daily_quiz_counts_once_with_rounds(self):
        self.sign_in()
        self.client.post(reverse('portal:battle-choose'), {'number': '7'})
        player = Player.objects.get(student=self.student)
        DailyQuiz.objects.create(student=self.student, course=self.course, day=battle.tashkent_today(), xp=20)
        self.earn(player, 15)
        table = battle.table(player.school)
        self.assertEqual([table['mine'][name] for name in ('score', 'xp', 'coins', 'people')], [135, 35, 100, 1])  # 100 coins of a lesson
        self.assertEqual(battle.heroes(player)[0]['score'], 135)
        reverse_award(actor=self.admin, entry_id=CoinEntry.objects.get(kind='earn').pk, reason='Xato berilgan', key=uuid.uuid4())
        self.assertEqual(battle.table(player.school)['mine']['score'], 35)  # taken back
        Player.objects.update(hidden_at=timezone.now())
        self.assertEqual(battle.table(player.school)['mine']['score'], 0)
        Student.objects.filter(pk=self.student.pk).update(status='left', left_on=self.today)
        Player.objects.update(hidden_at=None)
        self.assertEqual(battle.table(player.school)['mine']['score'], 15)

    def test_invitation_puts_the_newcomer_into_the_school(self):
        self.assertRedirects(self.client.get(reverse('portal:battle')), reverse('portal:join'))
        school = self.player('Laylo Karimova', 5, 30).school
        link = reverse('portal:join') + f'?school={school.pk}'
        self.assertContains(self.client.get(link), '5-maktab jamoasiga')
        self.client.post(link, {**ANSWERS, 'name': 'Islom', 'school': school.pk})
        self.assertEqual(Player.objects.get(name='Islom').school, school)
        page = self.client.get(reverse('portal:battle'))
        self.assertContains(page, 'yana 2 ta maktabdosh')
        self.assertContains(page, 'Laylo K.')
        self.assertNotContains(page, 'Karimova')
        self.assertRedirects(self.client.get(link), reverse('portal:battle'))
        self.client.cookies.clear()
        self.assertEqual(self.client.get(reverse('portal:join') + '?school=xato').status_code, 200)

    def test_pages_and_choice(self):
        self.client.post(reverse('portal:join'), ANSWERS)
        self.assertContains(self.client.get(reverse('portal:battle')), 'Maktabimni tanlash')
        url = reverse('portal:battle-choose')
        self.assertEqual(self.client.post(url, {'number': 'yomon'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'school': 'xato'}).status_code, 400)
        self.assertRedirects(self.client.post(url, {'number': '12'}), reverse('portal:battle'))
        self.assertContains(self.client.get(url), 'almashtirish mumkin')
        self.assertNotContains(self.client.get(reverse('portal:rating')), reverse('portal:battle'))  # schools are ranked only in the battle
        self.assertContains(self.client.get(reverse('portal:home')), reverse('portal:battle'))
        self.assertContains(self.client.get(reverse('portal:battle') + '?by=all'), 'Boshidan beri')

    def test_only_management_names_and_removes_schools(self):
        url = reverse('portal:schools')
        self.login_as(self.teacher)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.login_as(self.admin)
        for _ in range(2):
            self.client.post(url, {'names': '1-akademik litsey\n\n 1-Akademik  litsey\n15'})
        self.assertEqual(set(School.objects.values_list('name', flat=True)), {'1-akademik litsey', '15-maktab'})
        row = School.objects.get(name='1-akademik litsey')
        self.assertContains(self.client.get(url), '1-akademik litsey')
        self.client.post(reverse('portal:school-hide', args=[row.pk]))
        with self.assertRaises(ValidationError):
            battle.choose(self.player('Laylo'), school_id=row.pk)
