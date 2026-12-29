import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q

from academics.models import Course, Group, Record, Student
from gamification.models import Redemption, Reward


class StudentAccess(models.Model):
    """Mini App login of one pupil (D42). It is not a CRM user and opens nothing in the CRM."""
    student = models.OneToOneField(Student, primary_key=True, on_delete=models.PROTECT, related_name='access')
    password = models.CharField(max_length=128)
    # Keyed mark of the password the centre gave, so nobody else gets the same one (D71). Empty once the pupil chose their own.
    given_mark = models.CharField(max_length=64, null=True, blank=True)
    # A new key on every password reset ends all earlier sign-ins.
    session_key = models.UUIDField(default=uuid.uuid4)
    # Siblings may share one phone, so this is not unique.
    telegram_id = models.BigIntegerField(null=True, blank=True)
    # Empty = the pupil gets evening reminders. Nullable, so the previous release can still write rows.
    reminders_off_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class PupilPhoto(models.Model):
    """The pupil's own Telegram photo (D67), 256x256 JPEG. Only the pupil sees it, in the profile."""
    access = models.OneToOneField(StudentAccess, primary_key=True, on_delete=models.CASCADE, related_name='+')
    source = models.CharField(max_length=64)  # Telegram's mark of the photo: the same one is not downloaded twice
    image = models.BinaryField()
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
    # Five steps (D53). `level` stays as the coarse group that contests use; both are kept in step by set_grade().
    GRADES = ((1, 'Oson'), (2, 'O‘rta'), (3, 'O‘rta+'), (4, 'Qiyin'), (5, 'Juda qiyin'))
    LEVEL_OF_GRADE = {1: 1, 2: 2, 3: 2, 4: 3, 5: 3}
    GRADE_OF_LEVEL = {1: 1, 2: 2, 3: 4}

    course = models.ForeignKey(Course, on_delete=models.PROTECT, verbose_name='Kurs (fan)', related_name='questions')
    level = models.PositiveSmallIntegerField('Daraja', choices=LEVELS, default=1)
    grade = models.PositiveSmallIntegerField('Daraja', choices=GRADES, null=True)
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
    def step(self):
        return self.grade or self.GRADE_OF_LEVEL[self.level]

    @property
    def step_name(self):
        return dict(self.GRADES)[self.step]

    def set_grade(self, grade):
        self.grade, self.level = grade, self.LEVEL_OF_GRADE[grade]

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
    seen_at = models.DateTimeField(null=True)  # management has read it (D89)

    class Meta:
        ordering = ['-created_at', '-pk']


class School(Record):
    """A school in the weekly battle (D54). Players add a school only by its number; other names come from management."""
    name = models.CharField('Maktab', max_length=80)
    key = models.CharField(max_length=80, unique=True)  # one school, however it is typed
    hidden_at = models.DateTimeField(null=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class StaffChat(models.Model):
    """Where the bot writes to an administrator or the owner (D94)."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, primary_key=True, on_delete=models.CASCADE, related_name='+')
    telegram_id = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)


class Player(Record):
    """Someone who plays in the Mini App (D53): a guest from outside, or a pupil's playing side.

    A guest is never a Student: nothing here opens the CRM, coins or groups.
    """
    AGES = ((1, '7–9'), (2, '10–12'), (3, '13–15'), (4, '16–18'), (5, '19+'))
    CHILD = 3  # up to this age group the phone number is a parent's
    GENDERS = (('m', 'O‘g‘il'), ('f', 'Qiz'))

    student = models.OneToOneField(Student, on_delete=models.PROTECT, null=True, blank=True, related_name='player')
    name = models.CharField(max_length=180)
    phone = models.CharField(max_length=20, blank=True)
    age = models.PositiveSmallIntegerField(choices=AGES, null=True)
    gender = models.CharField(max_length=1, choices=GENDERS, blank=True)
    agreed_at = models.DateTimeField(null=True)
    telegram_id = models.BigIntegerField(null=True, unique=True)
    session_key = models.UUIDField(default=uuid.uuid4)
    # Half lives left at lives_at (play.HALVES is full, also while lives_at is empty); one comes back every play.REFILL.
    lives = models.PositiveSmallIntegerField(default=5)
    lives_at = models.DateTimeField(null=True)
    reminders_off_at = models.DateTimeField(null=True)
    school = models.ForeignKey(School, on_delete=models.PROTECT, null=True, related_name='players')
    school_since = models.DateField(null=True)  # XP counts for the school from this day
    # Management hides a rude name from the open rating.
    hidden_at = models.DateTimeField(null=True)
    phone_verified_at = models.DateTimeField(null=True)  # Telegram confirmed the number (D62)
    seen_on = models.DateField(null=True)  # last day a guest opened the app; a year without it deletes the guest (D61)


class Round(Record):
    """One practice round, one level test or one small game.

    The kinds of games are in games.NAMES: their questions and answers have another shape, so code that reads
    those two fields must filter by kind.
    """
    KINDS = (('practice', 'Mashq'), ('level', 'Daraja testi'))
    player = models.ForeignKey(Player, on_delete=models.PROTECT, related_name='rounds')
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='+')
    kind = models.CharField(max_length=8, choices=KINDS)
    day = models.DateField(db_index=True)
    questions = models.JSONField(default=list)
    answers = models.JSONField(default=list)  # [choice, right, step] in the order of questions
    right = models.PositiveSmallIntegerField(default=0)
    xp = models.PositiveSmallIntegerField(default=0)
    grade = models.PositiveSmallIntegerField(choices=Question.GRADES, null=True)  # result of a level test, or the level of a game
    stars = models.PositiveSmallIntegerField(null=True)  # of a finished game level (D82): 0 is not passed
    finished_at = models.DateTimeField(null=True)

    class Meta:
        ordering = ['-created_at']


class GroupGuide(models.Model):
    """What the teacher tells newcomers about a group: for which level it is and what it studies now."""
    group = models.OneToOneField(Group, primary_key=True, on_delete=models.CASCADE, related_name='guide')
    grade_from = models.PositiveSmallIntegerField(choices=Question.GRADES)
    grade_to = models.PositiveSmallIntegerField(choices=Question.GRADES)
    topic = models.CharField(max_length=120, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    updated_at = models.DateTimeField(auto_now=True)


class TrialRequest(Record):
    """A guest wants a free trial lesson. Management calls back."""
    STATUSES = (('new', 'Yangi'), ('called', 'Bog‘lanildi'), ('joined', 'O‘quvchi bo‘ldi'), ('declined', 'Kelmadi'))
    player = models.ForeignKey(Player, on_delete=models.PROTECT, related_name='trials')
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='+')
    group = models.ForeignKey(Group, on_delete=models.PROTECT, null=True, related_name='+')
    grade = models.PositiveSmallIntegerField(choices=Question.GRADES, null=True)
    status = models.CharField(max_length=8, choices=STATUSES, default='new')
    handled_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, related_name='+')

    class Meta:
        ordering = ['-created_at']


class InviteOffer(models.Model):
    """How many coins a pupil gets for a friend who enrols. The newest row is the present promise."""
    amount = models.PositiveIntegerField()
    set_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='+')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']


class Invite(Record):
    """A guest who came by a pupil's link (D57). Management pays once, when the guest studies here."""
    friend = models.OneToOneField(Player, on_delete=models.PROTECT, related_name='invite')
    inviter = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='invites')
    amount = models.PositiveIntegerField()  # promised when the friend came; a later change of the offer does not touch it
    student = models.OneToOneField(Student, on_delete=models.PROTECT, null=True, related_name='+')  # who the friend became
    paid_at = models.DateTimeField(null=True)
    paid_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, related_name='+')

    class Meta:
        ordering = ['-created_at']
