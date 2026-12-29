"""The mended questions reach a site that was filled before the mend (D96)."""
from django.test import TestCase

from academics.models import Course

from .bank_fixes import FIXES, PLACES, mend
from .models import Question
from .starter import BANK, SUBJECTS
from .questions import read_bank


class BankFixTests(TestCase):
    def test_a_filled_database_becomes_the_bank(self):
        for bank, subject in SUBJECTS.items():
            fixes = FIXES.get(subject, {})
            rows = {row['text']: row for row in read_bank((BANK / f'{bank}.txt').read_text(encoding='utf-8').splitlines())}
            course = Course.objects.create(name=subject)
            for text, pairs in fixes.items():
                self.assertEqual(len(dict(pairs)), len(pairs), text)
                new = rows[dict(pairs).get(text, text)]
                old = {now: was for was, now in pairs}
                Question.objects.create(course=course, grade=new['grade'], level=new['level'], answer=new['answer'],
                    **{place: old.get(new[place], new[place]) for place in PLACES})
                self.assertTrue(Question.objects.filter(course=course, text=text).exists(), text)
            for _ in range(2):  # the second time changes nothing
                mend(Question)
                for row in Question.objects.filter(course=course):
                    self.assertEqual({place: getattr(row, place) for place in PLACES}, {place: rows[row.text][place] for place in PLACES})
                self.assertEqual(Question.objects.filter(course=course).count(), len(fixes))

    def test_a_teachers_own_words_stay(self):
        course = Course.objects.create(name='Ingliz tili')
        words = {'option_1': 'ever', 'option_2': 'since', 'option_3': 'ago', 'option_4': 'last', 'explanation': 'O‘qituvchi izohi'}
        row = Question.objects.create(course=course, text='Have you ___ eaten sushi?', answer=1, **words)
        mend(Question)
        row.refresh_from_db()
        self.assertEqual({place: getattr(row, place) for place in words}, words)
