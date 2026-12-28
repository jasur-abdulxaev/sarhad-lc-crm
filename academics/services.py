from datetime import date, timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, F, OuterRef, Q
from django.utils import timezone

from cloudflare.compat import advisory_lock
from accounts.models import User
from accounts.policies import is_management
from . import leaving
from .models import AuditEvent, Course, Enrollment, Group, LessonSession, Room, SessionRoster, Student, TeacherProfile, TeachingAssignment


class Conflict(Exception):
    pass


GONE = (Student.Status.LEFT, Student.Status.ARCHIVED)


def _actor(actor):
    actor = User.objects.select_for_update().get(pk=actor.pk)
    if not is_management(actor):
        raise PermissionDenied
    return actor


def _safe(obj):
    # Names, contacts and free-form student/profile content are not copied to audit.
    safe = {}
    for key in ('status', 'is_active', 'capacity', 'monthly_price', 'price_override',
                'start_date', 'end_date', 'join_date', 'leave_date', 'group_id', 'teacher_id', 'student_id',
                'planned_weekdays'):
        if hasattr(obj, key):
            value = getattr(obj, key)
            safe[key] = str(value) if value is not None else None
    return safe


def _audit(actor, obj, action, fields, reason='', before=None):
    AuditEvent.objects.create(actor=actor, action=action, entity=obj._meta.model_name,
                              entity_id=obj.pk, changes={'fields': list(fields), 'before': before, 'after': _safe(obj)}, reason=reason)


def _version(obj, expected):
    if obj.version != expected:
        raise Conflict('Ma’lumot boshqa oynada o‘zgargan. Yangilab, qayta urinib ko‘ring.')


def _overlap(qs, start_field, end_field, start, end):
    if end is not None:
        qs = qs.filter(**{start_field + '__lte': end})
    return qs.filter(Q(**{end_field + '__isnull': True}) | Q(**{end_field + '__gte': start}))


def _peak(rows):
    events = {}
    for start, end in rows:
        events[start] = events.get(start, 0) + 1
        if end and end < date.max:
            day_after = end + timedelta(days=1)
            events[day_after] = events.get(day_after, 0) - 1
    total = peak = 0
    for _, delta in sorted(events.items()):
        total += delta
        peak = max(peak, total)
    return peak


STUDENT_CODE_PREFIX = 'SLC-'
STUDENT_CODE_LOCK = 51001  # fixed advisory-lock key for student codes


def next_student_code():
    """Next SLC-00001 style code. A transaction-level advisory lock serialises concurrent creates."""
    from django.db.models import IntegerField, Max
    from django.db.models.functions import Cast, Substr

    from cloudflare.compat import numbered
    advisory_lock(STUDENT_CODE_LOCK)
    last = numbered(Student.objects.all(), 'internal_code', STUDENT_CODE_PREFIX).annotate(
        number=Cast(Substr('internal_code', len(STUDENT_CODE_PREFIX) + 1), IntegerField())).aggregate(m=Max('number'))['m'] or 0
    return f'{STUDENT_CODE_PREFIX}{last + 1:05d}'


@transaction.atomic
def save_record(*, actor, model, data, pk=None, expected_version=None):
    actor = _actor(actor)
    if model not in (Course, Room, Group, Student):
        raise ValidationError('Qo‘llab-quvvatlanmagan obyekt.')
    allowed = {
        Course: {'name', 'description', 'monthly_price', 'is_active'},
        Room: {'name', 'capacity', 'is_active'},
        Group: {'name', 'course', 'capacity', 'start_date', 'end_date', 'monthly_price', 'status', 'planned_weekdays'},
        Student: {'internal_code', 'full_name', 'phone', 'parent_contact', 'parent_contact_name', 'notes', 'status'},
    }[model]
    if set(data) - allowed:
        raise ValidationError('Noma’lum maydon.')
    if model == Student and pk and data.get('status') in GONE:
        leaving.lock_groups(pk)
    obj = model.objects.select_for_update().get(pk=pk) if pk else model()
    if model == Group and (not pk or obj.planned_weekdays) and not data.get('planned_weekdays', obj.planned_weekdays):
        raise ValidationError('Kamida bitta dars kunini tanlang.')
    before = _safe(obj) if pk else None
    previous_course_id = obj.course_id if model == Group and pk else None
    if pk:
        _version(obj, expected_version)
    for key, value in data.items():
        setattr(obj, key, value.strip() if isinstance(value, str) else value)
    if model == Student:
        # Owner 2026-12-21: the system gives each new student a short, unique ID; nobody invents one.
        obj.internal_code = (obj.internal_code or '').strip().upper() or (obj.internal_code if pk else next_student_code())
    if model == Group:
        course = Course.objects.select_for_update().get(pk=obj.course_id)
        if obj.status == Group.Status.ACTIVE and not course.is_active:
            raise ValidationError('Faol guruh uchun faol kurs tanlang.')
        if pk:
            if obj.course_id != previous_course_id and (obj.enrollments.exists() or obj.assignments.exists()):
                raise ValidationError('Biriktirish tarixi bor guruhning kursini o‘zgartirib bo‘lmaydi; yangi guruh yarating.')
            ranges = obj.enrollments.values_list('join_date', 'leave_date')
            if _peak(ranges) > obj.capacity:
                raise ValidationError('Sig‘im mavjud o‘quvchilar sonidan kichik bo‘lolmaydi.')
            for start, end in list(ranges) + list(obj.assignments.values_list('start_date', 'end_date')):
                if start < obj.start_date or (obj.end_date and (end is None or end > obj.end_date)):
                    raise ValidationError('Guruh sanalari mavjud biriktirish tarixini kesib tashlay olmaydi.')
    obj.full_clean()
    if pk:
        obj.version += 1
    obj.save()
    _audit(actor, obj, 'updated' if pk else 'created', data.keys(), before=before)
    obj.bills = _finish(actor, obj, 'O‘quvchi markazdan ketdi' if model == Student else 'Guruh yopildi') if pk else []
    return obj


def _finish(actor, obj, reason):
    """What ends together with a pupil or a group (D72). Returns the bills it lowered."""
    if isinstance(obj, Student) and obj.has_left:
        return leaving.leave(actor, obj, reason)
    if isinstance(obj, Group) and obj.status in leaving.CLOSED:
        return leaving.close_group(actor, obj, reason)
    return []


@transaction.atomic
def archive_record(*, actor, model, pk, expected_version, reason, status='archived'):
    if not reason.strip():
        raise ValidationError('Arxivlash sababi kerak.')
    actor = _actor(actor)
    if model == Student:
        leaving.lock_groups(pk)
    obj = model.objects.select_for_update().get(pk=pk)
    before = _safe(obj)
    _version(obj, expected_version)
    if model in (Course, Room):
        obj.is_active = False
    elif model in (Group, Student):
        obj.status = status
    else:
        raise ValidationError('Arxivlash mumkin emas.')
    obj.version += 1
    obj.save()
    _audit(actor, obj, 'archived', ['status' if hasattr(obj, 'status') else 'is_active'], reason, before=before)
    obj.bills = _finish(actor, obj, reason)
    return obj


def _within_group(group, start, end):
    if end is not None and end < start:
        raise ValidationError('Oxirgi sana boshlanish sanasidan oldin bo‘lolmaydi.')
    if start < group.start_date or (group.end_date and (end is None or end > group.end_date)):
        raise ValidationError('Sana oralig‘i guruh sanalariga mos bo‘lishi kerak.')


def student_time_clash(student_ids, sessions, exclude_group_id=None):
    """First (lesson, other roster row) where a student already sits in another lesson at the same time."""
    # Owner 2026-12-21: a student in two groups must not have overlapping lessons.
    busy = SessionRoster.objects.filter(student_id__in=student_ids, session__local_date=OuterRef('local_date'),
        session__starts_at__lt=OuterRef('ends_at'), session__ends_at__gt=OuterRef('starts_at')).exclude(
        session__status='cancelled')
    if exclude_group_id:
        busy = busy.exclude(session__group_id=exclude_group_id)
    lesson = sessions.exclude(status='cancelled').filter(Exists(busy)).order_by('local_date', 'starts_at').first()
    if lesson is None:
        return None
    other = SessionRoster.objects.filter(student_id__in=student_ids, session__local_date=lesson.local_date,
        session__starts_at__lt=lesson.ends_at, session__ends_at__gt=lesson.starts_at).exclude(
        session__status='cancelled').exclude(session__group_id=exclude_group_id).select_related(
        'student', 'session__group').first()
    return lesson, other


def clash_message(other):
    s = other.session
    return (f'{other.student.full_name} shu vaqtda «{s.group.name}» guruhida darsda: '
            f'{s.local_date:%d.%m.%Y}, {s.starts_at:%H:%M}–{s.ends_at:%H:%M}. Vaqtlari to‘qnashmaydigan guruh yoki vaqt tanlang.')


def _future_sessions(group_id, start, end):
    sessions = LessonSession.objects.filter(
        group_id=group_id, status='scheduled', local_date__gte=start, local_date__gt=timezone.localdate())
    if end is not None:
        sessions = sessions.filter(local_date__lte=end)
    locked = list(sessions.select_for_update().order_by('pk').values_list('pk', 'local_date'))
    today = timezone.localdate()
    return [pk for pk, day in locked if day > today]


def _tashkent_now():
    return timezone.localtime()


def _today_open_sessions(group_id, start, end):
    """D36: a student enrolled today joins today's lessons that have not ended yet."""
    now = _tashkent_now()
    today = now.date()
    if start > today or (end is not None and end < today):
        return []
    return list(LessonSession.objects.filter(group_id=group_id, status='scheduled', local_date=today,
        ends_at__gt=now.time()).select_for_update().order_by('pk').values_list('pk', flat=True))


def _bump_roster_versions(session_ids):
    LessonSession.objects.filter(pk__in=session_ids).update(version=F('version') + 1, updated_at=timezone.now())


def _reassign_lessons(actor, group, teacher, start, end):
    """Moves unmarked lessons materialized for a previous teacher to the new assignment.

    Lessons keep a teacher snapshot. Without this, a replacement teacher cannot open
    lessons already generated from the weekly schedule. Marked/past lessons keep their author.
    """
    sessions = LessonSession.objects.select_for_update().filter(
        group=group, status='scheduled', local_date__gte=max(start, timezone.localdate()),
    ).exclude(teacher=teacher).order_by('local_date', 'starts_at', 'pk')
    if end is not None:
        sessions = sessions.filter(local_date__lte=end)
    sessions = [session for session in sessions if not session.roster.exclude(mark=SessionRoster.Mark.UNMARKED).exists()]
    for session in sessions:
        if LessonSession.objects.filter(teacher=teacher, local_date=session.local_date,
                starts_at__lt=session.ends_at, ends_at__gt=session.starts_at).exclude(
                status='cancelled').exclude(pk=session.pk).exists():
            raise ValidationError(f'Yangi o‘qituvchining {session.local_date:%d.%m.%Y} '
                                  f'{session.starts_at:%H:%M} darsi boshqa dars bilan kesishadi.')
    for session in sessions:
        previous_teacher = session.teacher_id
        session.teacher = teacher
        session.version += 1
        session.save(update_fields=['teacher', 'version', 'updated_at'])
        AuditEvent.objects.create(actor=actor, action='lesson.teacher_changed', entity='lessonsession',
            entity_id=session.pk, changes={'before': str(previous_teacher), 'after': str(teacher.pk)})
    return len(sessions)


@transaction.atomic
def add_assignment(*, actor, group_id, teacher, start_date, end_date=None):
    actor = _actor(actor)
    # Same lock as lesson creation: teacher collision checks see a stable schedule.
    advisory_lock(73420301)
    group = Group.objects.select_for_update().get(pk=group_id)
    teacher = User.objects.select_for_update().get(pk=teacher.pk)
    if not teacher.is_active or teacher.role != User.Role.TEACHER or group.status not in ('draft', 'active'):
        raise ValidationError('Faol o‘qituvchi va ochiq guruh kerak.')
    _within_group(group, start_date, end_date)
    if _overlap(group.assignments.all(), 'start_date', 'end_date', start_date, end_date).exists():
        raise ValidationError('Bu davr uchun guruhga o‘qituvchi biriktirilgan. Avval eski davrni yakunlang.')
    assignment = TeachingAssignment(group=group, teacher=teacher, start_date=start_date, end_date=end_date)
    assignment.full_clean()
    assignment.save()
    _reassign_lessons(actor, group, teacher, start_date, end_date)
    _audit(actor, assignment, 'assigned', ['teacher', 'start_date', 'end_date'])
    return assignment


@transaction.atomic
def add_enrollment(*, actor, group_id, student, join_date, leave_date=None, price_override=None):
    actor = _actor(actor)
    # Same lock as lesson creation (taken before the group lock there too): student clash checks see a stable timetable.
    advisory_lock(73420301)
    group = Group.objects.select_for_update().get(pk=group_id)
    student = Student.objects.select_for_update().get(pk=student.pk)
    if not student.parent_contact_complete:
        raise ValidationError('Guruhga qo‘shishdan oldin ota yoki onaning telefon raqami va ism-familiyasini to‘ldiring.')
    if group.status not in ('draft', 'active') or student.status != Student.Status.ACTIVE:
        raise ValidationError('Faol o‘quvchi va ochiq guruh kerak.')
    if join_date < timezone.localdate():
        # D38: no backdated enrollments; past rosters and attendance stay as they were.
        raise ValidationError('Qo‘shilgan sana bugun yoki kelajakda bo‘lishi kerak.')
    _within_group(group, join_date, leave_date)
    if _overlap(group.enrollments.filter(student=student), 'join_date', 'leave_date', join_date, leave_date).exists():
        raise ValidationError('O‘quvchi bu davrda ushbu guruhga allaqachon yozilgan.')
    ranges = list(group.enrollments.values_list('join_date', 'leave_date')) + [(join_date, leave_date)]
    if _peak(ranges) > group.capacity:
        raise ValidationError('Guruh sig‘imi to‘lgan.')
    upcoming = _today_open_sessions(group.pk, join_date, leave_date) + _future_sessions(group.pk, join_date, leave_date)
    clash = student_time_clash([student.pk], LessonSession.objects.filter(pk__in=upcoming), exclude_group_id=group.pk)
    if clash:
        raise ValidationError(clash_message(clash[1]))
    enrollment = Enrollment(group=group, student=student, join_date=join_date,
                            leave_date=leave_date, price_override=price_override)
    enrollment.full_clean()
    enrollment.save()
    session_ids = upcoming
    existing = set(SessionRoster.objects.filter(
        session_id__in=session_ids, student=student).values_list('session_id', flat=True))
    missing = [pk for pk in session_ids if pk not in existing]
    SessionRoster.objects.bulk_create([SessionRoster(session_id=pk, student=student) for pk in missing])
    _bump_roster_versions(missing)
    _audit(actor, enrollment, 'enrolled', ['student', 'join_date', 'leave_date', 'price_override'])
    return enrollment


@transaction.atomic
def close_period(*, actor, model, pk, end_date, expected_version, reason):
    actor = _actor(actor)
    if model not in (TeachingAssignment, Enrollment):
        raise ValidationError('Noto‘g‘ri davr turi.')
    group_id = model.objects.values_list('group_id', flat=True).get(pk=pk)
    Group.objects.select_for_update().get(pk=group_id)
    if model == Enrollment:
        Student.objects.select_for_update().get(enrollments=pk)  # before the enrollment, as bills do
    obj = model.objects.select_for_update().get(pk=pk)
    before = _safe(obj)
    _version(obj, expected_version)
    start = obj.start_date if model == TeachingAssignment else obj.join_date
    old_end = obj.end_date if model == TeachingAssignment else obj.leave_date
    today = timezone.localdate()
    if not reason.strip() or end_date < start or end_date < today:
        raise ValidationError('Sabab va bugungi yoki kelajakdagi to‘g‘ri yakun sana kerak; tarix o‘zgarmaydi.')
    if old_end is not None and end_date > old_end:
        raise ValidationError('Davrni uzaytirish uchun yangi biriktirish yarating.')
    field = 'end_date' if model == TeachingAssignment else 'leave_date'
    setattr(obj, field, end_date)
    obj.version += 1
    obj.full_clean()
    obj.save()
    if model == Enrollment and end_date != old_end and end_date < date.max:
        leaving.drop_lessons(obj, end_date + timedelta(days=1), old_end)
    _audit(actor, obj, 'period.closed', [field], reason, before=before)
    obj.bills = leaving.lower_bills(actor, obj, reason) if model == Enrollment else []
    return obj


@transaction.atomic
def save_teacher(*, actor, teacher_id, first_name, last_name, private_contact, notes, expected_version):
    actor = _actor(actor)
    teacher = User.objects.select_for_update().get(pk=teacher_id, role=User.Role.TEACHER)
    profile = TeacherProfile.objects.filter(user=teacher).first()
    if (profile.version if profile else 0) != expected_version:
        raise Conflict('Profil o‘zgargan. Yangilab, qayta urinib ko‘ring.')
    teacher.first_name, teacher.last_name = first_name.strip(), last_name.strip()
    teacher.full_clean(exclude=['password'])
    teacher.save(update_fields=['first_name', 'last_name'])
    profile = profile or TeacherProfile(user=teacher, version=0)
    profile.private_contact, profile.notes = private_contact.strip(), notes.strip()
    profile.full_clean()
    profile.version += 1
    profile.save()
    _audit(actor, profile, 'teacher.updated', ['first_name', 'last_name', 'private_contact', 'notes'])
    return teacher
