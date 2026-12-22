import uuid

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import ArrayField, DateRangeField, RangeOperators
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone
from django.db.models import F, Func, Q, Value
from django.db.models.functions import Lower

from .contacts import valid_contact_phone, validate_contact_name, validate_contact_phone


WEEKDAYS = ('Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba', 'Yakshanba')


def date_span(start, end):
    return Func(F(start), F(end), Value('[]'), function='DATERANGE', output_field=DateRangeField())


class Record(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True


class Course(Record):
    name = models.CharField('Nomi', max_length=120)
    description = models.TextField('Tavsif', blank=True, max_length=2000)
    monthly_price = models.PositiveBigIntegerField('Standart oylik narx (so‘m)', default=0)
    is_active = models.BooleanField('Faol', default=True)

    class Meta:
        ordering = ['name']
        constraints = [models.UniqueConstraint(Lower('name'), name='unique_course_name')]

    def __str__(self):
        return self.name


class Room(Record):
    name = models.CharField('Xona nomi', max_length=120)
    capacity = models.PositiveSmallIntegerField('Sig‘im')
    is_active = models.BooleanField('Faol', default=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(Lower('name'), name='unique_room_name'),
            models.CheckConstraint(condition=Q(capacity__gt=0), name='room_capacity_positive'),
        ]

    def __str__(self):
        return self.name


class Group(Record):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Tayyorlanmoqda'
        ACTIVE = 'active', 'Faol'
        COMPLETED = 'completed', 'Yakunlangan'
        ARCHIVED = 'archived', 'Arxivlangan'

    name = models.CharField('Guruh nomi', max_length=120)
    course = models.ForeignKey(Course, on_delete=models.PROTECT, verbose_name='Kurs')
    capacity = models.PositiveSmallIntegerField('Sig‘im')
    start_date = models.DateField('Boshlanish sanasi')
    end_date = models.DateField('Oxirgi sana', null=True, blank=True)
    monthly_price = models.PositiveBigIntegerField('Oylik tarif (so‘m)', default=0)
    planned_weekdays = ArrayField(models.PositiveSmallIntegerField(validators=[MaxValueValidator(6)]),
                                  size=7, default=list, blank=True)
    status = models.CharField('Holat', choices=Status.choices, max_length=12, default=Status.DRAFT)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(Lower('name'), name='unique_group_name'),
            models.CheckConstraint(condition=Q(capacity__gt=0), name='group_capacity_positive'),
            models.CheckConstraint(condition=Q(end_date__isnull=True) | Q(end_date__gte=F('start_date')), name='group_valid_dates'),
            models.CheckConstraint(condition=Q(status__in=['draft', 'active', 'completed', 'archived']), name='group_valid_status'),
            models.CheckConstraint(condition=Q(planned_weekdays__contained_by=list(range(7))),
                                   name='group_valid_planned_weekdays'),
        ]

    def __str__(self):
        return self.name


class Student(Record):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Faol'
        PAUSED = 'paused', 'Tanaffusda'
        LEFT = 'left', 'Ketgan'
        ARCHIVED = 'archived', 'Arxivlangan'

    internal_code = models.CharField('Ichki ID', max_length=32, unique=True)
    full_name = models.CharField('F.I.Sh.', max_length=180)
    phone = models.CharField('Telefon (ixtiyoriy)', max_length=40, blank=True)
    parent_contact = models.CharField('Ota yoki onaning telefon raqami', max_length=120, validators=[validate_contact_phone])
    parent_contact_name = models.CharField('Kontakt egasining ism-familiyasi', max_length=180, default='', validators=[validate_contact_name])
    notes = models.TextField('Ichki izoh', max_length=2000, blank=True)
    status = models.CharField('Holat', choices=Status.choices, max_length=12, default=Status.ACTIVE)
    # D42: the day the pupil left. Coins stay frozen for one month from here, then expire.
    left_on = models.DateField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ['full_name', 'internal_code']
        constraints = [models.CheckConstraint(condition=Q(status__in=['active', 'paused', 'left', 'archived']), name='student_valid_status')]

    def __str__(self):
        return f'{self.full_name} ({self.internal_code})'

    @property
    def has_left(self):
        return self.status in (self.Status.LEFT, self.Status.ARCHIVED)

    def save(self, *args, **kwargs):
        if not self.has_left:
            self.left_on = None
        elif self.left_on is None:
            self.left_on = timezone.localdate()
        super().save(*args, **kwargs)

    @property
    def parent_contact_complete(self):
        return bool(self.parent_contact_name.strip() and valid_contact_phone(self.parent_contact))


class TeacherProfile(Record):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    private_contact = models.CharField('Kontakt (ixtiyoriy)', max_length=120, blank=True)
    notes = models.TextField('Ichki izoh', max_length=2000, blank=True)

    def clean(self):
        if self.user_id and self.user.role != 'TEACHER':
            raise ValidationError('Faqat o‘qituvchi profili mumkin.')


class TeachingAssignment(Record):
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name='assignments')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='teaching_assignments')
    start_date = models.DateField('Boshlanish sanasi')
    end_date = models.DateField('Oxirgi faol sana', null=True, blank=True)

    class Meta:
        ordering = ['-start_date', 'created_at']
        constraints = [
            models.CheckConstraint(condition=Q(end_date__isnull=True) | Q(end_date__gte=F('start_date')), name='assignment_valid_dates'),
            ExclusionConstraint(name='assignment_no_overlap', expressions=[
                ('group', RangeOperators.EQUAL), (date_span('start_date', 'end_date'), RangeOperators.OVERLAPS),
            ]),
        ]


class Enrollment(Record):
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name='enrollments')
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='enrollments')
    join_date = models.DateField('Qo‘shilgan sana')
    leave_date = models.DateField('Oxirgi o‘qish sanasi', null=True, blank=True)
    price_override = models.PositiveBigIntegerField('Individual oylik tarif (ixtiyoriy)', null=True, blank=True)

    class Meta:
        ordering = ['-join_date', 'created_at']
        constraints = [
            models.CheckConstraint(condition=Q(leave_date__isnull=True) | Q(leave_date__gte=F('join_date')), name='enrollment_valid_dates'),
            ExclusionConstraint(name='enrollment_no_overlap', expressions=[
                ('group', RangeOperators.EQUAL), ('student', RangeOperators.EQUAL),
                (date_span('join_date', 'leave_date'), RangeOperators.OVERLAPS),
            ]),
        ]


class AuditEvent(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=40)
    entity = models.CharField(max_length=40)
    entity_id = models.UUIDField()
    changes = models.JSONField(default=dict)
    reason = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']


class LessonSchedule(Record):
    group = models.ForeignKey(Group, on_delete=models.PROTECT)
    room = models.ForeignKey(Room, on_delete=models.PROTECT)
    weekday = models.PositiveSmallIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(weekday__lte=6), name='schedule_weekday'),
            models.CheckConstraint(condition=Q(end_date__gte=F('start_date')), name='schedule_dates'),
            models.CheckConstraint(condition=Q(ends_at__gt=F('starts_at')), name='schedule_times'),
        ]


class LessonSession(Record):
    # Retained for historical data created before lesson topics were removed.
    topic = models.CharField(max_length=180, blank=True)
    billing_superseded = models.BooleanField(default=False)
    schedule = models.ForeignKey(LessonSchedule, on_delete=models.PROTECT, null=True, blank=True)
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name='lessons')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    room = models.ForeignKey(Room, on_delete=models.PROTECT)
    local_date = models.DateField()
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    status = models.CharField(max_length=12, default='scheduled', choices=[
        ('scheduled', 'Rejalashtirilgan'), ('completed', 'O‘tilgan'), ('cancelled', 'Bekor qilingan'),
    ])
    makeup_for = models.OneToOneField('self', on_delete=models.PROTECT, null=True, blank=True,
                                      related_name='makeup')

    class Meta:
        ordering = ['local_date', 'starts_at', 'id']
        constraints = [
            models.CheckConstraint(condition=Q(ends_at__gt=F('starts_at')), name='lesson_valid_times'),
            models.CheckConstraint(condition=Q(status__in=['scheduled', 'completed', 'cancelled']), name='lesson_valid_status'),
        ]


class SessionRoster(models.Model):
    class Mark(models.TextChoices):
        UNMARKED = 'unmarked', 'Belgilanmagan'
        PRESENT = 'present', 'Keldi'
        LATE = 'late', 'Kechikdi'
        ABSENT = 'absent', 'Kelmadi'
        EXCUSED = 'excused', 'Sababli'

    MARK_OPTIONS = ((Mark.PRESENT, Mark.PRESENT.label), (Mark.ABSENT, Mark.ABSENT.label))

    @classmethod
    def display_mark(cls, mark):
        return {cls.Mark.LATE: cls.Mark.PRESENT, cls.Mark.EXCUSED: cls.Mark.ABSENT}.get(mark, mark)

    session = models.ForeignKey(LessonSession, on_delete=models.PROTECT, related_name='roster')
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    mark = models.CharField(max_length=10, choices=Mark.choices, default=Mark.UNMARKED)
    grade = models.PositiveSmallIntegerField(null=True, blank=True)
    exam_score = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['session', 'student'], name='unique_session_student'),
            models.CheckConstraint(condition=Q(mark__in=['unmarked', 'present', 'late', 'absent', 'excused']), name='roster_valid_mark'),
            models.CheckConstraint(condition=Q(grade__lte=100), name='roster_grade_at_most_100'),
            models.CheckConstraint(condition=Q(exam_score__lte=100), name='roster_exam_score_at_most_100'),
        ]


class StudyMaterial(Record):
    class Kind(models.TextChoices):
        ONLINE_LESSON = 'online_lesson', 'Onlayn dars'
        MATERIAL = 'material', 'O‘quv materiali'

    group = models.ForeignKey(Group, on_delete=models.PROTECT)
    title = models.CharField(max_length=150)
    kind = models.CharField(max_length=15, choices=Kind.choices)
    url = models.URLField(max_length=1000)
    archived = models.BooleanField(default=False)

    class Meta:
        ordering = ['archived', '-created_at']
        constraints = [models.UniqueConstraint(fields=['group', 'kind', 'url'], name='unique_group_material_url')]


class LessonExam(models.Model):
    session = models.OneToOneField(LessonSession, on_delete=models.PROTECT, primary_key=True, related_name='exam')
    title = models.CharField(max_length=150)
