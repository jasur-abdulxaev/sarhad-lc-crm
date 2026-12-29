"""What the app needs before anybody can play: subjects, their ready questions and the gifts (D92).

A fresh database has none of them, and the cloud has no console, so management loads them once with a button.
Running it again adds only what is missing and never changes what is there.
"""
import uuid
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from academics.models import AuditEvent, Course
from academics.services import save_record
from accounts.policies import management_required
from gamification.gifts import GIFTS
from gamification.models import Reward
from gamification.services import save_catalog
from .models import Question, RewardPhoto
from .questions import read_bank

BANK = Path(__file__).resolve().parent / 'bank'
SUBJECTS = {'ingliz-tili': 'Ingliz tili', 'matematika': 'Matematika', 'ona-tili': 'Ona tili', 'tarix': 'Tarix', 'turk-tili': 'Turk tili'}
GIFT_REASON = 'Sovg‘alar ro‘yxati, 2026-12-24'


def add_questions(course, bank, approver=None):
    """(added, already there). Drafts, unless somebody answers for them."""
    rows = read_bank((BANK / f'{bank}.txt').read_text(encoding='utf-8').splitlines())
    with transaction.atomic():
        known = {row.text: row for row in Question.objects.filter(course=course)}
        for row in rows:  # questions loaded before the five steps existed
            old = known.get(row['text'])
            if old and old.grade is None:
                old.set_grade(row['grade'])
                old.save(update_fields=['grade', 'level', 'updated_at'])
        extra = {'status': Question.Status.APPROVED, 'approved_by': approver} if approver else {}
        new = [Question(course=course, **row, **extra) for row in rows if row['text'] not in known]
        Question.objects.bulk_create(new)
        if approver and new:
            AuditEvent.objects.create(actor=approver, action='questions.loaded', entity='course', entity_id=course.pk,
                changes={'approved': len(new)})
    return len(new), len(rows) - len(new)


def add_gifts(actor, stock=0):
    added = 0
    for slug, name, coins, _, _ in GIFTS:
        if Reward.objects.filter(name=name).exists():
            continue
        row = save_catalog(actor=actor, model=Reward, key=uuid.uuid4(), reason=GIFT_REASON,
            data={'name': name, 'coin_price': coins, 'stock': stock, 'is_active': True})
        RewardPhoto.objects.create(reward=row, image=(settings.BASE_DIR / 'static' / 'gifts' / f'{slug}.jpg').read_bytes())
        added += 1
    return added


def needed():
    return not Question.objects.exists() or not Reward.objects.exists()


@management_required
@require_POST
@transaction.atomic
def fill(request):
    questions = 0
    for bank, name in SUBJECTS.items():
        course = Course.objects.filter(name__iexact=name).first() or save_record(actor=request.user, model=Course, data={'name': name})
        if course.is_active:  # an archived subject stays out of the app
            questions += add_questions(course, bank, approver=request.user)[0]
    gifts = add_gifts(request.user)
    messages.success(request, f'{questions} ta savol va {gifts} ta sovg‘a qo‘shildi.')
    return redirect('dashboard')
