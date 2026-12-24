"""Daily five questions, XP, streak and badges (D49). XP is never spent and never becomes coins."""
import random
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, F, Max, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from academics.lessons import tashkent_today
from academics.models import Course, LessonSession, SessionRoster
from gamification.models import CoinEntry
from .models import DailyQuiz, Player, Question, QuizAnswer, Round, StudentAccess
from .rating import scopes

SIZE = 5
KEEP_DAYS = 60  # older answer details are dropped, so the table and the nightly copy stay small
XP_CORRECT = 2
XP_FINISH = 5
STREAK_XP = {7: 50, 30: 150, 100: 500}
UNLOCK = {2: 15, 3: 40, 4: 80, 5: 150}  # correct answers in the course that open the next level
DAY_NAMES = ('Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya')


def _course_for(student, day):
    """A pupil of several courses gets them in turn, one a day."""
    ids = [pk for pk, _ in scopes(student, 'course')]
    ready = list(Course.objects.filter(pk__in=ids).annotate(
        ready=Count('questions', filter=Q(questions__status='approved'))).filter(ready__gte=SIZE).order_by('name'))
    return ready[day.toordinal() % len(ready)] if ready else None


def level_in(student, course):
    rounds = Round.objects.filter(player__student=student, course=course, finished_at__isnull=False)
    correct = (DailyQuiz.objects.filter(student=student, course=course).aggregate(total=Sum('right'))['total'] or 0) + (
        rounds.filter(kind='practice').aggregate(total=Sum('right'))['total'] or 0)
    tested = rounds.filter(kind='level').values_list('grade', flat=True).first() or 1
    return max([tested, *(level for level, needed in UNLOCK.items() if correct >= needed)])


def steps(questions):
    return {pk: grade or Question.GRADE_OF_LEVEL[level] for pk, grade, level in questions.values_list('pk', 'grade', 'level')}


def _pick(student, course):
    from .contests import reserved_questions
    approved = Question.objects.filter(course=course, status='approved')
    free = approved.exclude(pk__in=reserved_questions(course))
    if free.count() >= SIZE:
        approved = free
    pool = steps(approved)
    top = level_in(student, course)
    unlocked = {pk: step for pk, step in pool.items() if step <= top}
    pool = unlocked if len(unlocked) >= SIZE else pool
    seen = dict(QuizAnswer.objects.filter(quiz__student=student, question__in=pool).order_by().values('question').annotate(
        last=Max('quiz__day')).values_list('question', 'last'))
    fresh = [pk for pk in pool if pk not in seen]
    chosen = random.sample(fresh, min(SIZE, len(fresh)))
    chosen += sorted(seen, key=seen.get)[:SIZE - len(chosen)]  # the longest ago first
    return sorted(chosen, key=pool.get)


def today_quiz(student):
    return DailyQuiz.objects.filter(student=student, day=tashkent_today()).select_related('course').first()


@transaction.atomic
def start(student):
    """Today's quiz, made on the first visit. None when no course has enough approved questions."""
    StudentAccess.objects.select_for_update().get(pk=student.pk)  # two taps make one quiz
    quiz = today_quiz(student)
    if quiz is None:
        day = tashkent_today()
        course = _course_for(student, day)
        if course is None:
            return None
        QuizAnswer.objects.filter(quiz__student=student, quiz__day__lt=day - timedelta(days=KEEP_DAYS)).delete()
        quiz = DailyQuiz.objects.create(student=student, course=course, day=day)
        QuizAnswer.objects.bulk_create([QuizAnswer(quiz=quiz, question_id=pk, position=number)
            for number, pk in enumerate(_pick(student, course), 1)])
    return quiz


@transaction.atomic
def answer(*, student, answer_id, choice):
    """Judge one answer once; a repeated tap returns the first result."""
    if choice not in (1, 2, 3, 4):
        raise ValidationError('Javoblardan birini tanlang.')
    quiz = DailyQuiz.objects.select_for_update().filter(student=student, day=tashkent_today()).first()
    row = quiz and quiz.answers.select_related('question').filter(pk=answer_id).first()
    if not row:
        raise ValidationError('Bu savol bugungi emas. Bugungi savollarni boshlang.')
    if row.choice is not None:
        return row
    row.choice, row.correct = choice, choice == row.question.answer
    row.save(update_fields=['choice', 'correct'])
    quiz.right += row.correct
    quiz.xp += XP_CORRECT if row.correct else 0
    if not quiz.answers.filter(choice__isnull=True).exists():
        quiz.finished_at = timezone.now()
        quiz.xp += XP_FINISH + STREAK_XP.get(streak(student, including=quiz.day)['current'], 0)
    quiz.save(update_fields=['right', 'xp', 'finished_at'])
    return row


def total_xp(student):
    daily = DailyQuiz.objects.filter(student=student).aggregate(total=Sum('xp'))['total'] or 0
    return daily + (Round.objects.filter(player__student=student).aggregate(total=Sum('xp'))['total'] or 0)


def streak(student, including=None):
    """Days in a row with the daily questions or any round, so a guest who becomes a pupil keeps the fire (D59).

    Today is not lost until midnight, so a streak may end yesterday.
    """
    days = set(DailyQuiz.objects.filter(student=student, finished_at__isnull=False).values_list('day', flat=True))
    days.update(Round.objects.filter(player__student=student, finished_at__isnull=False).order_by().values_list('day', flat=True))
    if including:
        days.add(including)
    return streak_of(days)


def streak_of(days):
    today = tashkent_today()
    best = run = 0
    previous = None
    for day in sorted(days):
        run = run + 1 if previous and day - previous == timedelta(days=1) else 1
        best, previous = max(best, run), day
    current = run if previous and previous >= today - timedelta(days=1) else 0
    monday = today - timedelta(days=today.weekday())
    week = [{'name': DAY_NAMES[number], 'done': monday + timedelta(days=number) in days,
        'today': number == today.weekday()} for number in range(7)]
    return {'current': current, 'best': best, 'week': week, 'done_today': today in days,
        'next': next((goal for goal in STREAK_XP if goal > current), None)}


def next_lesson(student):
    now = timezone.localtime()
    return LessonSession.objects.filter(roster__student=student, status='scheduled', local_date__gte=now.date()).exclude(
        local_date=now.date(), ends_at__lte=now.time()).select_related('group', 'room').order_by('local_date', 'starts_at').first()


def _lessons_in_a_row(student):
    best = run = 0
    marks = SessionRoster.objects.filter(student=student, session__status='completed').exclude(
        mark__in=['unmarked', 'excused']).order_by('session__local_date', 'session__starts_at').values_list('mark', flat=True)
    for mark in marks:
        run = run + 1 if mark in ('present', 'late') else 0
        best = max(best, run)
    return best


def badges(student):
    """Badges come straight from the records, so a corrected mark corrects the badge too."""
    quizzes = DailyQuiz.objects.filter(student=student, finished_at__isnull=False)
    correct = (DailyQuiz.objects.filter(student=student).aggregate(total=Sum('right'))['total'] or 0) + (
        Round.objects.filter(player__student=student, kind='practice').aggregate(total=Sum('right'))['total'] or 0)
    perfect = quizzes.filter(right=SIZE).count()
    exam = SessionRoster.objects.filter(student=student).aggregate(best=Max('exam_score'))['best'] or 0
    coins = CoinEntry.objects.filter(wallet_id=student.pk, kind=CoinEntry.Kind.EARN).aggregate(
        total=Sum(F('amount') + Coalesce(F('reversal__amount'), Value(0))))['total'] or 0
    best = streak(student)['best']
    rows = [
        ('start', 'Birinchi qadam', 'Kunlik savollarni bir marta tugating', quizzes.count(), 1),
        ('flame', '7 kunlik olov', '7 kun ketma-ket savol yeching', best, 7),
        ('flame', '30 kunlik olov', '30 kun ketma-ket savol yeching', best, 30),
        ('star', 'Bexato', '5 savolning hammasiga to‘g‘ri javob bering', perfect, 1),
        ('book', 'Bilimdon', '100 ta to‘g‘ri javob to‘plang', correct, 100),
        ('calendar', 'Intizomli', '10 ta darsga ketma-ket keling', _lessons_in_a_row(student), 10),
        ('cap', 'A’lochi', 'Imtihondan 90 yoki undan yuqori ball oling', exam, 90),
        ('coin', 'Faol o‘quvchi', 'Darslarda 500 coin yig‘ing', max(coins, 0), 500),
    ]
    return [{'icon': icon, 'name': name, 'about': about, 'have': min(have, goal), 'goal': goal, 'done': have >= goal}
        for icon, name, about, have, goal in rows]


def reminders():
    """(chat, text) for pupils who have not finished today's questions and did not turn reminders off."""
    from .contests import current
    today, messages = tashkent_today(), []
    done = DailyQuiz.objects.filter(day=today, finished_at__isnull=False).values('student')
    for access in StudentAccess.objects.filter(telegram_id__isnull=False, reminders_off_at__isnull=True, student__status='active').exclude(
            student__in=done).select_related('student'):
        student = access.student
        lines = []
        if _course_for(student, today):
            state = streak(student)
            days = 0 if state['done_today'] else state['current']
            lines.append(f'🔥 {days} kunlik olovingiz o‘chmasin: bugungi 5 ta savol kutyapti.' if days
                else '📚 Bugungi 5 ta savol sizni kutyapti.')
        lines += [f'🏆 {row["contest"].course.name} kontesti bugun tugaydi. Hali qatnashmadingiz.'
            for row in current(student) if row['open'] and not row['days_left'] and not row['entry']]
        if lines:
            messages.append((access.telegram_id, '\n'.join([f'{student.full_name}!', *lines])))
    from . import play
    played = Round.objects.filter(day=today, finished_at__isnull=False).values('player')
    for player in Player.objects.filter(telegram_id__isnull=False, student__isnull=True, reminders_off_at__isnull=True).exclude(pk__in=played):
        days = play.streak(player)['current']
        messages.append((player.telegram_id, f'{player.name}!\n' + (f'🔥 {days} kunlik olovingiz o‘chmasin: bitta mashq yetadi.'
            if days else '❤️ Jonlaringiz to‘la. Bugun bitta mashq qilib, reytingda ko‘tariling.')))
    return messages
