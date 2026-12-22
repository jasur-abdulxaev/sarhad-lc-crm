import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q

from academics.models import Course, Record, Student
from gamification.models import Redemption, Reward


class StudentAccess(models.Model):
    """Mini App login of one pupil (D42). It is not a CRM user and opens nothing in the CRM."""
    student = models.OneToOneField(Student, primary_key=True, on_delete=models.PROTECT, related_name='access')
    password = models.CharField(max_length=128)
    # A new key on every password reset ends all earlier sign-ins.
    session_key = models.UUIDField(default=uuid.uuid4)
    # Siblings may share one phone, so this is not unique.
    telegram_id = models.BigIntegerField(null=True, blank=True)
    # Empty = the pupil gets evening reminders. Nullable, so the previous release can still write rows.
    reminders_off_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class RewardOrder(models.Model):
    """A reward ordered in the Mini App. Cancelled means that its coin entry has a reversal."""
    redemption = models.OneToOneField(Redemption, primary_key=True, on_delete=models.PROTECT, related_name='order')
    key = models.UUIDField(unique=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    delivered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='+')

    class Meta:
        constraints = [models.CheckConstraint(name='order_delivery_complete',
            condition=Q(delivered_at__isnull=True, delivered_by__isnull=True)
                | Q(delivered_at__isnull=False, delivered_by__isnull=False))]


class RewardPhoto(models.Model):
    # Kept in the DB like staff photos: no media volume to back up or serve separately.
    reward = models.OneToOneField(Reward, primary_key=True, on_delete=models.CASCADE, related_name='photo')
    image = models.BinaryField()
    updated_at = models.DateTimeField(auto_now=True)


class Question(Record):
    """One multiple-choice question. Pupils see it only after a teacher or administrator approves it (D49)."""
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Qoralama'
        APPROVED = 'approved', 'Tasdiqlangan'
        ARCHIVED = 'archived', 'Arxivda'

    LEVELS = ((1, 'Oson'), (2, 'O‘rta'), (3, 'Qiyin'))

    course = models.ForeignKey(Course, on_delete=models.PROTECT, verbose_name='Kurs (fan)', related_name='questions')
    level = models.PositiveSmallIntegerField('Daraja', choices=LEVELS, default=1)
    text = models.CharField('Savol', max_length=400)
    option_1 = models.CharField('A', max_length=200)
    option_2 = models.CharField('B', max_length=200)
    option_3 = models.CharField('C', max_length=200)
    option_4 = models.CharField('D', max_length=200)
    answer = models.PositiveSmallIntegerField('To‘g‘ri javob', choices=((1, 'A'), (2, 'B'), (3, 'C'), (4, 'D')))
    explanation = models.CharField('Izoh', max_length=400, blank=True)
    status = models.CharField('Holat', max_length=10, choices=Status.choices, default=Status.DRAFT)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='+')

    class Meta:
        ordering = ['level', 'created_at', 'id']
        constraints = [
            models.UniqueConstraint(fields=['course', 'text'], name='question_unique_text'),
            models.CheckConstraint(condition=Q(answer__in=[1, 2, 3, 4]), name='question_valid_answer'),
            models.CheckConstraint(condition=Q(level__in=[1, 2, 3]), name='question_valid_level'),
            models.CheckConstraint(condition=~Q(status='approved') | Q(approved_by__isnull=False), name='question_approver_known'),
        ]

    @property
    def options(self):
        return [(number, letter, getattr(self, f'option_{number}')) for number, letter in enumerate('ABCD', 1)]


class DailyQuiz(models.Model):
    """The five questions of one pupil for one day. Finishing it keeps the streak."""
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='quizzes')
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    day = models.DateField()
    right = models.PositiveSmallIntegerField(default=0)
    xp = models.PositiveIntegerField(default=0)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['student', 'day'], name='quiz_once_a_day')]


class QuizAnswer(models.Model):
    """Details of recent days only; the lasting result is on DailyQuiz (practice.KEEP_DAYS)."""
    quiz = models.ForeignKey(DailyQuiz, on_delete=models.PROTECT, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    position = models.PositiveSmallIntegerField()
    choice = models.PositiveSmallIntegerField(null=True, blank=True)
    # Kept as it was judged that day, even if the question is corrected later.
    correct = models.BooleanField(null=True, blank=True)

    class Meta:
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(fields=['quiz', 'position'], name='quiz_unique_position'),
            models.UniqueConstraint(fields=['quiz', 'question'], name='quiz_unique_question'),
            models.CheckConstraint(name='quiz_answer_complete', condition=Q(choice__isnull=True, correct__isnull=True)
                | Q(choice__in=[1, 2, 3, 4], correct__isnull=False)),
        ]


class Contest(Record):
    """A contest in one subject (D50). Opened, closed and paid by management; coins are real gifts."""
    course = models.ForeignKey(Course, on_delete=models.PROTECT, verbose_name='Fan', related_name='contests')
    level = models.PositiveSmallIntegerField('Eng qiyin savol darajasi', choices=Question.LEVELS, default=2)
    starts_on = models.DateField('Boshlanish kuni')
    ends_on = models.DateField('Oxirgi kun')
    prize_1 = models.PositiveSmallIntegerField('1-o‘rin, coin', default=50)
    prize_2 = models.PositiveSmallIntegerField('2-o‘rin, coin', default=30)
    prize_3 = models.PositiveSmallIntegerField('3-o‘rin, coin', default=20)
    # Fixed when the contest is opened, so everybody answers the same questions.
    questions = models.JSONField(default=list, editable=False)
    cancelled_at = models.DateTimeField(null=True, blank=True, editable=False)
    awarded_at = models.DateTimeField(null=True, blank=True, editable=False)
    awarded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name='+', editable=False)

    class Meta:
        ordering = ['-ends_on', '-created_at']
        constraints = [
            models.CheckConstraint(condition=Q(ends_on__gte=models.F('starts_on')), name='contest_valid_days'),
            models.CheckConstraint(condition=Q(prize_1__lte=100, prize_2__lte=100, prize_3__lte=100), name='contest_prize_at_most_100'),
            models.CheckConstraint(condition=Q(awarded_at__isnull=True, awarded_by__isnull=True)
                | Q(awarded_at__isnull=False, awarded_by__isnull=False, cancelled_at__isnull=True), name='contest_award_complete'),
        ]

    @property
    def prizes(self):
        return self.prize_1, self.prize_2, self.prize_3


class ContestEntry(models.Model):
    """One attempt of one pupil."""
    contest = models.ForeignKey(Contest, on_delete=models.PROTECT, related_name='entries')
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='contest_entries')
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(null=True, blank=True)
    seconds = models.PositiveIntegerField(default=0)
    right = models.PositiveSmallIntegerField(default=0)
    answers = models.JSONField(default=dict)
    place = models.PositiveSmallIntegerField(null=True, blank=True)
    prize = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['contest', 'student'], name='contest_one_attempt'),
            models.UniqueConstraint(fields=['contest', 'place'], name='contest_unique_place'),
        ]


class Feedback(models.Model):
    """A pupil's message to the centre, read by management."""
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='+')
    text = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']
