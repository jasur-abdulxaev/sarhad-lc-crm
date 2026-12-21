"""Lesson writes always recheck authorization under database locks."""
from datetime import timedelta
from zoneinfo import ZoneInfo

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.db.models import Q
from django.http import Http404
from django.utils import timezone

from accounts.models import User
from accounts.policies import is_management
from .selectors import visible_sessions
from .models import AuditEvent, Enrollment, Group, LessonSchedule, LessonSession, Room, SessionRoster
from .services import _actor, _version, clash_message


@transaction.atomic
def create_schedules(*, actor, weekdays, replace_id=None, expected_version=None, **kwargs):
    actor = _actor(actor)
    if not weekdays or any(type(day) is not int or day not in range(7) for day in weekdays):
        raise ValidationError('Kamida bitta to‘g‘ri hafta kunini tanlang.')
    if replace_id and len(set(weekdays)) != 1:
        raise ValidationError('Almashtirishda faqat bitta hafta kuni tanlanadi.')
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(73420301)')
    result = []
    for index, day in enumerate(sorted(set(weekdays))):
        result.append(create_schedule(actor=actor, weekday=day,
            replace_id=replace_id if index == 0 else None,
            expected_version=expected_version if index == 0 else None, **kwargs))
    return result


@transaction.atomic
def create_schedule(*, actor, group_id, room_id, weekday, start_date, end_date, starts_at, ends_at,
                    replace_id=None, expected_version=None, reason=''):
    actor = _actor(actor)
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(73420301)')
    if (start_date < tashkent_today() or end_date < start_date or (end_date - start_date).days > 366
            or weekday not in range(7)):
        raise ValidationError('Jadval bugundan boshlab ko‘pi bilan 366 kun oralig‘ida bo‘lsin.')
    if replace_id:
        # Enrollment changes lock the group before touching any scheduled roster.
        Group.objects.select_for_update().get(pk=group_id)
        old = LessonSchedule.objects.select_for_update().get(pk=replace_id)
        _version(old, expected_version)
        if not old.is_active or old.group_id != group_id or start_date <= tashkent_today() or not reason.strip():
            raise ValidationError('Jadval faqat ertadan, shu guruh uchun va sabab bilan almashtiriladi.')
        future = LessonSession.objects.select_for_update().filter(schedule=old, local_date__gte=start_date).exclude(status='cancelled')
        if future.exclude(status='scheduled').exists() or SessionRoster.objects.filter(session__in=future).exclude(mark='unmarked').exists():
            raise ValidationError('Belgilangan darslar o‘zgarmaydi.')
        for session in future:
            cancel_session(actor=actor, session_id=session.pk, expected_version=session.version, reason=reason)
            LessonSession.objects.filter(pk=session.pk).update(billing_superseded=True)
        old.is_active = False
        old.version += 1
        old.save()
    schedule = LessonSchedule(group_id=group_id, room_id=room_id, weekday=weekday,
        start_date=start_date, end_date=end_date, starts_at=starts_at, ends_at=ends_at)
    schedule.full_clean()
    schedule.save()
    day = start_date + timedelta(days=(weekday - start_date.weekday()) % 7)
    if day > end_date:
        raise ValidationError('Tanlangan hafta kuni sana oralig‘ida yo‘q.')
    while day <= end_date:
        session = create_session(actor=actor, group_id=group_id, room_id=room_id,
            local_date=day, starts_at=starts_at, ends_at=ends_at)
        session.schedule = schedule
        session.save(update_fields=['schedule'])
        day += timedelta(days=7)
    AuditEvent.objects.create(actor=actor, action='schedule.created', entity='lessonschedule',
        entity_id=schedule.pk, reason=reason, changes={'replaces': str(replace_id) if replace_id else None})
    return schedule


@transaction.atomic
def create_session(*, actor, group_id, room_id, local_date, starts_at, ends_at, makeup_for=None):
    actor = _actor(actor)
    # A single transaction lock serializes room/teacher/group collision checks,
    # including requests from different administrators and empty schedules.
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(73420301)')
    group = Group.objects.select_for_update().get(pk=group_id)
    room = Room.objects.select_for_update().get(pk=room_id)
    if local_date < tashkent_today():
        raise ValidationError('O‘tgan sanaga yangi dars yaratib bo‘lmaydi.')
    if (group.status != 'active' or not room.is_active or room.capacity < group.capacity
            or local_date < group.start_date or (group.end_date and local_date > group.end_date)
            or starts_at >= ends_at):
        raise ValidationError('Guruh, xona sig‘imi yoki dars vaqti mos emas.')
    assignment = group.assignments.select_for_update().filter(start_date__lte=local_date).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=local_date)
    ).first()
    if assignment is None or not assignment.teacher.is_active:
        raise ValidationError('Dars sanasiga faol teacher biriktiring.')
    teacher = User.objects.select_for_update().get(pk=assignment.teacher_id)
    if not teacher.is_active or teacher.role != User.Role.TEACHER:
        raise ValidationError('Faol teacher kerak.')
    collisions = LessonSession.objects.filter(local_date=local_date, starts_at__lt=ends_at,
                                              ends_at__gt=starts_at).exclude(status='cancelled')
    if collisions.filter(Q(room=room) | Q(teacher=teacher) | Q(group=group)).exists():
        raise ValidationError('Xona, teacher yoki guruh vaqti boshqa dars bilan kesishadi.')
    enrolled = list(Enrollment.objects.filter(group=group, join_date__lte=local_date).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=local_date)).values_list('student_id', flat=True))
    if enrolled:
        other = SessionRoster.objects.filter(student_id__in=enrolled, session__local_date=local_date,
            session__starts_at__lt=ends_at, session__ends_at__gt=starts_at).exclude(session__status='cancelled').exclude(
            session__group=group).select_related('student', 'session__group').first()
        if other:
            raise ValidationError(clash_message(other))
    original = None
    if makeup_for:
        original = LessonSession.objects.select_for_update().get(pk=makeup_for)
        if (original.status != 'cancelled' or original.billing_superseded or original.group_id != group.pk
                or original.local_date > local_date or hasattr(original, 'makeup')):
            raise ValidationError('Makeup uchun shu guruhning bekor qilingan darsi kerak.')
    session = LessonSession.objects.create(group=group, teacher=teacher, room=room,
        local_date=local_date, starts_at=starts_at, ends_at=ends_at, makeup_for=original)
    enrollments = Enrollment.objects.filter(group=group, join_date__lte=local_date).filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=local_date)
    )
    SessionRoster.objects.bulk_create([SessionRoster(session=session, student_id=e.student_id) for e in enrollments])
    AuditEvent.objects.create(actor=actor, action='lesson.created', entity='lessonsession',
        entity_id=session.pk, changes={'makeup_for': str(makeup_for) if makeup_for else None})
    return session


def tashkent_today():
    return timezone.localtime(timezone.now(), ZoneInfo('Asia/Tashkent')).date()


def attendance_summary(session):
    marks = list(session.roster.values_list('mark', flat=True)) if session.status != 'cancelled' else []
    marked = sum(mark != 'unmarked' for mark in marks)
    attended = sum(SessionRoster.display_mark(mark) == SessionRoster.Mark.PRESENT for mark in marks)
    return {'marked': marked, 'unmarked': marks.count('unmarked'),
            'percent': round(attended * 100 / marked, 1) if marked else None,
            'formula': 'present / (present+absent) v2'}


@transaction.atomic
def mark_attendance(*, actor, session_id, expected_version, marks, reason='', allow_clear=False):
    actor = User.objects.select_for_update().get(pk=actor.pk)
    session = visible_sessions(actor).select_for_update().filter(pk=session_id).first()
    if session is None:
        raise Http404
    today = tashkent_today()
    if actor.role == User.Role.TEACHER and session.local_date != today:
        raise PermissionDenied('ATTENDANCE_DATE_LOCKED')
    if session.local_date > today or session.status == 'cancelled':
        raise PermissionDenied('Bu darsga davomat belgilash mumkin emas.')
    if is_management(actor) and not reason.strip():
        raise ValidationError('Boshqaruv tuzatishi uchun sabab kerak.')
    _version(session, expected_version)
    rows = {str(row.student_id): row for row in session.roster.select_for_update()}
    if not marks or set(marks) - set(rows):
        raise ValidationError('Davomat faqat dars rosteri uchun belgilanadi.')
    allowed = {value for value, _ in SessionRoster.MARK_OPTIONS}
    if allow_clear and actor.role == User.Role.TEACHER:
        allowed.add(SessionRoster.Mark.UNMARKED)
    if any(value not in allowed and not (value == rows[key].mark == SessionRoster.Mark.UNMARKED)
           for key, value in marks.items()):
        raise ValidationError('Noto‘g‘ri davomat holati.')
    before = {key: rows[key].mark for key in marks}
    for key, value in marks.items():
        if SessionRoster.display_mark(before[key]) != value:
            rows[key].mark = value
            rows[key].save(update_fields=['mark'])
    session.version += 1
    session.save(update_fields=['version', 'updated_at'])
    AuditEvent.objects.create(actor=actor, action='attendance.saved', entity='lessonsession',
        entity_id=session.pk, changes={'before': before, 'after': {key: rows[key].mark for key in marks}}, reason=reason)
    return session


@transaction.atomic
def cancel_session(*, actor, session_id, expected_version, reason):
    actor = _actor(actor)
    session = LessonSession.objects.select_for_update().get(pk=session_id)
    _version(session, expected_version)
    if session.local_date < tashkent_today() or not reason.strip():
        raise ValidationError('O‘tgan dars o‘zgarmaydi; bekor qilish sababi kerak.')
    if session.status != 'scheduled' or session.roster.exclude(mark='unmarked').exists():
        raise ValidationError('Faqat belgilanmagan rejalashtirilgan dars bekor qilinadi.')
    session.status = 'cancelled'
    session.version += 1
    session.save()
    AuditEvent.objects.create(actor=actor, action='lesson.cancelled', entity='lessonsession',
                              entity_id=session.pk, reason=reason)
    return session
