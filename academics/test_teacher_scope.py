"""A teacher meets only their own groups, pupils and subject on every page they can reach (owner, 2026-12-25)."""
import html
import re
import uuid

from django.test import TestCase, override_settings

from gamification.models import CoinEntry
from portal.models import Question

from .models import Course, Enrollment, Group, Student, TeachingAssignment
from .tests import DataMixin

LINK = re.compile(r'href="(/[^"#]*)"')
ID = re.compile(r'[0-9a-f-]{36}')


@override_settings(SECURE_SSL_REDIRECT=False)
class TeacherScopeTests(DataMixin, TestCase):
    def setUp(self):
        history = Course.objects.create(name='Tarix fani', monthly_price=1)
        self.far = Group.objects.create(name='Tarix 9-sinf', course=history, capacity=5, start_date=self.start, status='active')
        self.far_pupil = Student.objects.create(internal_code='S003', full_name='Begona Tarixchi', parent_contact='+999000000003',
            parent_contact_name='Guardian Three')
        TeachingAssignment.objects.create(group=self.far, teacher=self.other, start_date=self.start)
        Enrollment.objects.create(group=self.far, student=self.far_pupil, join_date=self.start)
        self.question = Question.objects.create(course=history, text='Tarix savoli', option_1='a', option_2='b', option_3='c', option_4='d',
            answer=1, status='approved', approved_by=self.other)

    def crawl(self):
        seen, queue, pages = {'/'}, ['/'], {}
        while queue and len(pages) < 80:
            url = queue.pop(0)
            page = self.client.get(url, follow=True)
            self.assertEqual(page.status_code, 200, url)
            if 'html' not in page.get('Content-Type', ''):
                continue
            pages[url] = html.unescape(page.content.decode())
            for link in LINK.findall(pages[url]):
                kind = ID.sub('X', re.sub(r'=[^&]*', '', html.unescape(link)))
                if kind not in seen and not link.startswith(('/static', '/logout')):
                    seen.add(kind)
                    queue.append(html.unescape(link))
        return pages

    def test_no_page_shows_another_teachers_data(self):
        self.login_as(self.teacher)
        pages = self.crawl()
        self.assertGreater(len(pages), 8)
        self.assertTrue(any(self.group.name in text for text in pages.values()))
        for url, text in pages.items():
            for foreign in (self.foreign_group.name, self.foreign.full_name, self.far.name, self.far_pupil.full_name, 'Tarix fani'):
                self.assertNotIn(foreign, text, url)

    def test_typed_addresses_stay_closed(self):
        self.login_as(self.teacher)
        for group, pupil in ((self.foreign_group, self.foreign), (self.far, self.far_pupil)):
            for path in (f'/center/teaching/groups/{group.pk}/', f'/center/teaching/groups/{group.pk}/learning/grades/',
                    f'/coins/groups/{group.pk}/', f'/center/teaching/students/{pupil.pk}/'):
                self.assertEqual(self.client.get(path).status_code, 404, path)
            self.client.post(f'/coins/groups/{group.pk}/', {'student_id': pupil.pk, 'amount': 5, 'key': uuid.uuid4()})
        self.assertFalse(CoinEntry.objects.exists())
        self.assertEqual(self.client.get(f'/app/questions/{self.question.pk}/').status_code, 404)
