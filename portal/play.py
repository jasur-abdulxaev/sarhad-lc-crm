"""Open play for everybody (D53): lives, practice rounds, the level test and the trial lesson.

Being a Sarhad pupil is the "premium": lives never end, and coins, groups and the centre rating open.
"""
import random
import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.utils import timezone

from academics.lessons import tashkent_today
from academics.models import Course, Group, LessonSession
from . import practice, quests
from .contests import reserved_questions
from .models import Player, Question, Round, TrialRequest

LIVES = 5
HALVES = LIVES * 2  # one practice round or one game takes half a life; Player.lives counts halves
REFILL = timedelta(minutes=45)  # one half, so a night fills them all
FREE_PERFECT = 3  # rounds a day without a mistake that take nothing (D78)
# The heart is drawn from ten pieces, one for each half life, filled from the bottom: (left, top, height) in the picture.
PIECES = [(left, top, high) for top, high in ((15.4, 5), (12.9, 2.2), (10.4, 2.2), (7.9, 2.2), (4, 3.6)) for left in (3, 12.15)]
LOW = 4  # from here the result pages invite to a trial lesson
SIZE = 5
TEST_SIZE = 10
XP_RIGHT = 2
XP_FINISH = {'practice': 5, 'level': 10}
XP_DAY = 100  # more play than this teaches nothing new and would only buy a place in the rating
RECENT = 20  # rounds whose questions are not repeated while others are left
RESULTS = {
    1: ('Ajoyib boshlanish!', 'Endi poydevorni mustahkamlaymiz. Shu joydan boshlaganlar eng tez o‘sadi.'),
    2: ('Zo‘r, asosingiz bor!', 'Oddiy mavzularni bilasiz. Endi ularni ishonch bilan ishlatishni o‘rganamiz.'),
    3: ('Juda yaxshi natija!', 'O‘rtacha savollarni yecha olasiz. Bir qadamdan keyin qiyinlari ham osonlashadi.'),
    4: ('Kuchli natija!', 'Qiyin savollar ham sizni to‘xtata olmayapti. Endi imtihon darajasiga chiqamiz.'),
    5: ('Qoyil, cho‘qqiga yaqinsiz!', 'Eng qiyin savollarni ham yechdingiz. Sizga kuchli raqiblar va kontestlar kerak.'),
}


def is_member(player):
    return player.student_id is not None and player.student.status == 'active'


def hearts(player, now=None):
    """Half lives now, the pieces of the heart and when they come back. None for a Sarhad pupil: no limit."""
    if is_member(player):
        return None
    now = now or timezone.now()
    gained = int((now - player.lives_at) / REFILL) if player.lives_at else HALVES
    count = min(HALVES, player.lives + gained)
    wait = 0 if count == HALVES else int((player.lives_at + (gained + 1) * REFILL - now).total_seconds() // 60) + 1
    whole, half = divmod(count, 2)
    late = timedelta(seconds=59)  # the clock on the page shows whole minutes and must not promise too early
    return {'count': count, 'wait': wait, 'full': LIVES, 'label': f'{whole},5' if half else str(whole), 'low': count <= LOW, 'free': FREE_PERFECT,
        'next_at': wait and player.lives_at + (gained + 1) * REFILL + late, 'full_at': wait and player.lives_at + (HALVES - player.lives) * REFILL + late,
        'pieces': [{'left': f'{left:g}', 'top': f'{top:g}', 'high': f'{high:g}', 'state': 'on' if number < count else 'next' if number == count else 'off'}
            for number, (left, top, high) in enumerate(PIECES)]}


def spend(player):
    """Take half a life. The player is locked by the caller."""
    now = timezone.now()
    count = hearts(player, now)['count']
    if count == HALVES:
        player.lives_at = now
    else:
        player.lives_at += int((now - player.lives_at) / REFILL) * REFILL
    player.lives = max(count - 1, 0)
    player.save(update_fields=['lives', 'lives_at', 'updated_at'])


def subjects():
    return Course.objects.filter(is_active=True).annotate(ready=Count('questions', filter=Q(questions__status='approved'))).filter(
        ready__gte=TEST_SIZE).order_by('name')


def _pool(course):
    approved = practice.steps(Question.objects.filter(course=course, status='approved'))
    reserved = reserved_questions(course)
    free = {pk: step for pk, step in approved.items() if pk not in reserved}
    return free if len(free) >= TEST_SIZE else approved


def skill(player, course):
    """The latest level test, raised by practice since the beginning."""
    rounds = Round.objects.filter(player=player, course=course, finished_at__isnull=False)
    tested = rounds.filter(kind='level').values_list('grade', flat=True).first() or 1
    right = rounds.filter(kind='practice').aggregate(total=Sum('right'))['total'] or 0
    return max([tested, *(level for level, needed in practice.UNLOCK.items() if right >= needed)])


def _choose(player, course):
    pool, top = _pool(course), skill(player, course)
    seen = {uuid.UUID(pk) for row in Round.objects.filter(player=player, course=course, kind__in=XP_FINISH)[:RECENT] for pk in row.questions}
    # New questions near the player's own level first, then easier ones, then anything left.
    order = sorted(pool, key=lambda pk: (pk in seen, pool[pk] > top, top - pool[pk] > 1, random.random()))
    return [str(pk) for pk in sorted(order[:SIZE], key=pool.get)]


def _nearest(player, course, step, used):
    pool = _pool(course)
    seen = {pk for row in Round.objects.filter(player=player, course=course, kind__in=XP_FINISH)[:RECENT] for pk in row.questions}
    left = [pk for pk in pool if str(pk) not in used]
    return str(min(left, key=lambda pk: (abs(pool[pk] - step), str(pk) in seen, random.random())))


def _lock(player):
    return Player.objects.select_for_update(of=('self',)).select_related('student').get(pk=player.pk)


@transaction.atomic
def start(player, course, kind):
    """Continue the open round of today or begin a new one."""
    player, today = _lock(player), tashkent_today()
    rows = Round.objects.filter(player=player, course=course, kind=kind, day=today)
    # A level test is once a day: repeating it at once measures luck.
    found = rows.first() if kind == 'level' else rows.filter(finished_at__isnull=True).first()
    if found:
        return found
    if not subjects().filter(pk=course.pk).exists():
        raise ValidationError('Bu fan savollari hali tayyor emas.')
    if kind == 'level':
        chosen = [_nearest(player, course, 2 if (player.age or 0) >= Player.CHILD else 1, [])]
    else:
        left = hearts(player)
        if left and not left['count']:
            raise ValidationError('Jonlaringiz tugadi.', code='lives')
        chosen = _choose(player, course)
    return Round.objects.create(player=player, course=course, kind=kind, day=today, questions=chosen)


@transaction.atomic
def answer(*, player, round_id, position, choice):
    """Judge one answer once; a repeated tap changes nothing."""
    if choice not in (1, 2, 3, 4):
        raise ValidationError('Javoblardan birini tanlang.')
    player = _lock(player)
    row = Round.objects.select_related('course').get(pk=round_id, player=player, kind__in=XP_FINISH)
    if position < len(row.answers):
        return row
    if position != len(row.answers) or row.finished_at:
        raise ValidationError('Sahifani yangilab, qayta urinib ko‘ring.')
    question = Question.objects.get(pk=row.questions[position])
    right = choice == question.answer
    row.answers.append([choice, right, question.step])
    row.right += right
    level = row.kind == 'level'
    if not level and not is_member(player):
        # Only the first mistake of a round costs: a weak pupil is not thrown out after three rounds.
        if not right and row.right == len(row.answers) - 1:
            spend(player)
        elif row.right == len(row.questions) and Round.objects.filter(player=player, day=row.day, kind='practice', right=SIZE,
                finished_at__isnull=False).count() >= FREE_PERFECT:
            spend(player)
    step = min(max(question.step + (1 if right else -1), 1), 5)
    if len(row.answers) == (TEST_SIZE if level else len(row.questions)):
        if level:
            # The test walks up and down around the real level; its second half shows where it settled.
            tail = [item[2] for item in row.answers[TEST_SIZE // 2:]] + [step]
            row.grade = int(sum(tail) / len(tail) + 0.4) or 1
        earned = Round.objects.filter(player=player, day=row.day).aggregate(total=Sum('xp'))['total'] or 0
        row.xp = min(row.right * XP_RIGHT + XP_FINISH[row.kind], max(XP_DAY - earned, 0))
        row.finished_at = timezone.now()
    elif level:
        row.questions.append(_nearest(player, row.course, step, row.questions))
    row.save()
    if row.finished_at:
        quests.reward(player, row.course)
    return row


def questions_of(row):
    found = {str(item.pk): item for item in Question.objects.filter(pk__in=row.questions)}
    return [found[pk] for pk in row.questions]


def streak(player):
    return practice.streak_of(set(Round.objects.filter(player=player, finished_at__isnull=False).values_list('day', flat=True)))


def total_xp(player):
    if player.student_id:
        return practice.total_xp(player.student)
    return Round.objects.filter(player=player).aggregate(total=Sum('xp'))['total'] or 0


def groups_for(course, grade):
    """Real groups with a free place whose teacher said they suit this level. Never a made-up one."""
    today = tashkent_today()
    now = Q(enrollments__join_date__lte=today) & (Q(enrollments__leave_date__isnull=True) | Q(enrollments__leave_date__gte=today))
    rows = Group.objects.filter(course=course, status='active', guide__grade_from__lte=grade, guide__grade_to__gte=grade).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=today)).annotate(pupils=Count('enrollments__student', filter=now, distinct=True)).filter(
        pupils__lt=F('capacity')).select_related('guide').order_by(F('guide__grade_to') - F('guide__grade_from'), 'name')[:2]
    found = []
    for group in rows:
        lesson = LessonSession.objects.filter(group=group, status='scheduled', local_date__gte=today).order_by('local_date', 'starts_at').first()
        found.append({'group': group, 'topic': group.guide.topic, 'days': ', '.join(practice.DAY_NAMES[day] for day in group.planned_weekdays),
            'time': lesson and lesson.starts_at})
    return found


def result(row):
    """Encouraging and true: what already works, then the next step."""
    title, text = RESULTS[row.grade]
    best = max((step for _, right, step in row.answers if right), default=None)
    return {'title': title, 'text': text, 'best': dict(Question.GRADES).get(best), 'name': dict(Question.GRADES)[row.grade],
        'groups': groups_for(row.course, row.grade)}


@transaction.atomic
def ask_trial(player, course, group_id=None):
    """One open request per subject; asking again only changes the group."""
    player = _lock(player)
    if player.student_id or not player.phone:
        raise ValidationError('Sinov darsi yangi o‘quvchilar uchun.')
    grade = Round.objects.filter(player=player, course=course, kind='level', finished_at__isnull=False).values_list('grade', flat=True).first()
    group = next((row['group'] for row in groups_for(course, grade) if str(row['group'].pk) == group_id), None) if grade else None
    found = TrialRequest.objects.filter(player=player, course=course, status__in=['new', 'called']).first()
    if found:
        if group and found.group_id != group.pk:
            found.group = group
            found.save(update_fields=['group', 'updated_at'])
        return found
    return TrialRequest.objects.create(player=player, course=course, group=group, grade=grade)
