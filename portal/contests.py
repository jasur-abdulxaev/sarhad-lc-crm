"""Subject contests (D50): ten questions, one attempt, ten minutes, coins for the first three places."""
import random
import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from academics.lessons import tashkent_today
from academics.models import AuditEvent, Course, Student
from academics.services import _actor
from gamification.models import CoinWallet
from gamification.services import adjust
from . import notify
from .models import Contest, ContestEntry, Question, StudentAccess
from .rating import scopes, short_name

SIZE = 10
MINUTES = 10
GRACE = 30  # seconds for a slow connection
NEEDED = 5  # fewer right answers win no coins
MONTHLY_PRIZES = 1000  # coins for all contests that end in one month
MAX_DAYS = 14


@transaction.atomic
def create(*, actor, course, level, starts_on, ends_on, prizes):
    actor = _actor(actor)
    # One lock for all subjects: the monthly total is counted over every contest.
    list(Course.objects.select_for_update().filter(is_active=True).order_by('pk').values_list('pk', flat=True))
    if starts_on < tashkent_today():
        raise ValidationError('Boshlanish kuni bugundan oldin bo‘lmasin.')
    if ends_on < starts_on or (ends_on - starts_on).days >= MAX_DAYS:
        raise ValidationError(f'Kontest 1 kundan {MAX_DAYS} kungacha davom etadi.')
    if not prizes[0] >= prizes[1] >= prizes[2] >= 0 or prizes[0] > 100:
        raise ValidationError('Mukofot 100 coindan oshmasin va o‘rin pasaygani sari kamaysin.')
    live = Contest.objects.filter(cancelled_at__isnull=True)
    if live.filter(course=course, starts_on__lte=ends_on, ends_on__gte=starts_on).exists():
        raise ValidationError('Bu fanda shu kunlarda boshqa kontest bor.')
    spent = live.filter(ends_on__year=ends_on.year, ends_on__month=ends_on.month).aggregate(
        total=Sum(F('prize_1') + F('prize_2') + F('prize_3')))['total'] or 0
    if spent + sum(prizes) > MONTHLY_PRIZES:
        raise ValidationError(f'Oylik chegara {MONTHLY_PRIZES} coin. Shu oyda yana {max(MONTHLY_PRIZES - spent, 0)} coin qoldi.')
    pool = dict(Question.objects.filter(course=course, status='approved', level__lte=level).values_list('pk', 'level'))
    if len(pool) < SIZE:
        raise ValidationError(f'Bu fanda tanlangan darajagacha {len(pool)} ta tasdiqlangan savol bor, kamida {SIZE} ta kerak.')
    chosen = sorted(random.sample(list(pool), SIZE), key=pool.get)
    contest = Contest.objects.create(course=course, level=level, starts_on=starts_on, ends_on=ends_on,
        prize_1=prizes[0], prize_2=prizes[1], prize_3=prizes[2], questions=[str(pk) for pk in chosen])
    AuditEvent.objects.create(actor=actor, action='contest.created', entity='contest', entity_id=contest.pk,
        changes={'course': course.name, 'prizes': list(prizes), 'ends_on': ends_on.isoformat()})
    return contest


def reserved_questions(course):
    """Questions of unfinished contests: the daily quiz would show their answers."""
    rows = Contest.objects.filter(course=course, cancelled_at__isnull=True, ends_on__gte=tashkent_today())
    return {uuid.UUID(pk) for questions in rows.values_list('questions', flat=True) for pk in questions}


def current(student):
    """Contests of the pupil's own subjects: open now, or finished in the last week."""
    today = tashkent_today()
    rows = Contest.objects.filter(course__in=[pk for pk, _ in scopes(student, 'course')], cancelled_at__isnull=True,
        starts_on__lte=today, ends_on__gte=today - timedelta(days=7)).select_related('course').order_by('-ends_on', 'course__name')
    entries = {entry.contest_id: entry for entry in ContestEntry.objects.filter(contest__in=rows, student=student)}
    return [{'contest': row, 'open': row.ends_on >= today, 'entry': entries.get(row.pk),
        'days_left': (row.ends_on - today).days} for row in rows]


def questions_of(contest):
    found = {str(row.pk): row for row in Question.objects.filter(pk__in=contest.questions)}
    return [found[pk] for pk in contest.questions if pk in found]


def seconds_left(entry):
    return max(0, int(MINUTES * 60 - (timezone.now() - entry.started_at).total_seconds()))


@transaction.atomic
def begin(*, student, contest):
    StudentAccess.objects.select_for_update().get(pk=student.pk)  # two taps make one attempt
    contest = Contest.objects.select_for_update().get(pk=contest.pk)
    entry = ContestEntry.objects.filter(contest=contest, student=student).first()
    if entry:
        return entry
    if contest.cancelled_at or not contest.starts_on <= tashkent_today() <= contest.ends_on:
        raise ValidationError('Bu kontest hozir ochiq emas.')
    return ContestEntry.objects.create(contest=contest, student=student, started_at=timezone.now())


@transaction.atomic
def submit(*, student, contest, answers):
    """Accept the answers once; answers after the time limit are not counted."""
    entry = ContestEntry.objects.select_for_update().filter(contest=contest, student=student).first()
    if entry is None:
        raise ValidationError('Avval kontestni boshlang.')
    if entry.finished_at:
        return entry
    now = timezone.now()
    spent = int((now - entry.started_at).total_seconds())
    if spent <= MINUTES * 60 + GRACE:
        key = {str(row.pk): row.answer for row in questions_of(contest)}
        entry.answers = {pk: choice for pk, choice in answers.items() if pk in key and choice in (1, 2, 3, 4)}
        entry.right = sum(key[pk] == choice for pk, choice in entry.answers.items())
    entry.finished_at, entry.seconds = now, min(spent, MINUTES * 60)
    entry.save(update_fields=['finished_at', 'seconds', 'right', 'answers'])
    return entry


def ranked(contest):
    return contest.entries.filter(finished_at__isnull=False).select_related('student').order_by(
        '-right', 'seconds', 'finished_at', 'pk')


def board(contest, student):
    rows = [{'rank': rank, 'name': entry.student.full_name if entry.student_id == student.pk else short_name(entry.student.full_name),
        'me': entry.student_id == student.pk, 'score': entry.right, 'time': f'{entry.seconds // 60}:{entry.seconds % 60:02}',
        'prize': entry.prize} for rank, entry in enumerate(ranked(contest), 1)]
    mine = next((row for row in rows if row['me']), None)
    return {'rows': rows[:10], 'total': len(rows), 'mine': mine, 'outside': mine is not None and mine['rank'] > 10}


def ready_to_award(contest):
    return (not contest.cancelled_at and not contest.awarded_at and contest.ends_on < tashkent_today()
        and not contest.entries.filter(finished_at__isnull=True,
            started_at__gt=timezone.now() - timedelta(seconds=MINUTES * 60 + GRACE)).exists())


@transaction.atomic
def award(*, actor, contest_id):
    """Close the contest and pay the winners, once."""
    contest = Contest.objects.select_for_update().select_related('course').get(pk=contest_id)
    if contest.awarded_at:
        return contest
    actor = _actor(actor)
    if not ready_to_award(contest):
        raise ValidationError('Kontest hali tugamagan yoki bekor qilingan.')
    winners = ranked(contest).filter(right__gte=NEEDED, student__status=Student.Status.ACTIVE)[:3]
    for place, (entry, prize) in enumerate(zip(winners, contest.prizes, strict=False), 1):
        entry.place, entry.prize = place, prize
        entry.save(update_fields=['place', 'prize'])
        if prize:
            # Not a lesson award: the monthly rating counts only coins earned in class.
            adjust(actor=actor, student_id=entry.student_id, amount=prize, key=uuid.uuid5(contest.pk, str(place)),
                reason=f'Kontest: {contest.course.name}, {place}-o‘rin')
            notify.contest_won(entry.student_id, contest.course.name, place, prize,
                CoinWallet.objects.get(pk=entry.student_id).balance)
    contest.awarded_at, contest.awarded_by = timezone.now(), actor
    contest.version += 1
    contest.save(update_fields=['awarded_at', 'awarded_by', 'version', 'updated_at'])
    AuditEvent.objects.create(actor=actor, action='contest.awarded', entity='contest', entity_id=contest.pk)
    return contest


@transaction.atomic
def cancel(*, actor, contest_id):
    contest = Contest.objects.select_for_update().get(pk=contest_id)
    actor = _actor(actor)
    if contest.awarded_at:
        raise ValidationError('Mukofoti berilgan kontest bekor qilinmaydi.')
    if not contest.cancelled_at:
        contest.cancelled_at = timezone.now()
        contest.version += 1
        contest.save(update_fields=['cancelled_at', 'version', 'updated_at'])
        AuditEvent.objects.create(actor=actor, action='contest.cancelled', entity='contest', entity_id=contest.pk)
    return contest
