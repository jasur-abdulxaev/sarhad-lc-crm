from django.db.models import Count, Exists, OuterRef, Q
from django.http import Http404
from django.utils import timezone

from accounts.models import User
from accounts.policies import is_management

from .models import WEEKDAYS, Enrollment, Group, LessonSchedule, LessonSession, Student, TeachingAssignment
from .contacts import valid_contact_phone


def current_groups(user):
    today = timezone.localdate()
    assignments = TeachingAssignment.objects.filter(
        group_id=OuterRef('pk'), teacher_id=user.pk, teacher__is_active=True, start_date__lte=today,
    ).filter(Q(end_date__isnull=True) | Q(end_date__gte=today))
    return Group.objects.filter(
        Exists(assignments), status=Group.Status.ACTIVE, start_date__lte=today,
    ).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)) if user.is_active and user.role == 'TEACHER' else Group.objects.none()


def visible_sessions(actor):
    if not actor.is_active:
        return LessonSession.objects.none()
    if is_management(actor):
        return LessonSession.objects.all()
    if actor.role != User.Role.TEACHER:
        return LessonSession.objects.none()
    return LessonSession.objects.filter(teacher=actor, group__in=current_groups(actor))


def teacher_group_rows(user):
    today = timezone.localdate()
    groups = list(current_groups(user).values('id', 'name', 'course__name', 'status'))
    ids = [row['id'] for row in groups]
    members = Enrollment.objects.filter(group_id__in=ids, join_date__lte=today,
        student__status__in=[Student.Status.ACTIVE, Student.Status.PAUSED]).filter(
            Q(leave_date__isnull=True) | Q(leave_date__gte=today))
    counts = {row['group_id']: row['total'] for row in members.values('group_id').annotate(total=Count('pk'))}
    sessions = list(visible_sessions(user).filter(group_id__in=ids, local_date=today).exclude(
        status='cancelled').values('group_id', 'starts_at', 'ends_at', 'room__name'))
    for group in groups:
        group['member_count'] = counts.get(group['id'], 0)
        group['today_lessons'] = [row for row in sessions if row['group_id'] == group['id']]
    return groups


def teacher_group_detail(user, group_id):
    group = current_groups(user).filter(pk=group_id).values('id', 'name', 'course__name', 'status').first()
    if group is None:
        raise Http404
    today = timezone.localdate()
    group['students'] = list(Enrollment.objects.filter(
        group_id=group_id, join_date__lte=today,
        student__status__in=[Student.Status.ACTIVE, Student.Status.PAUSED],
    ).filter(Q(leave_date__isnull=True) | Q(leave_date__gte=today)).order_by('student__full_name').values(
        'student_id', 'student__internal_code', 'student__full_name', 'student__status',
        'student__parent_contact', 'student__parent_contact_name',
    ))
    for row in group['students']:
        if not valid_contact_phone(row['student__parent_contact']):
            row['student__parent_contact'] = ''
    return group


def teacher_group_info(user, group_id):
    """Group facts for the teacher journal side panel; never includes tariff or payment data."""
    info = current_groups(user).filter(pk=group_id).values(
        'course__name', 'capacity', 'start_date', 'end_date').first()
    if info is None:
        raise Http404
    today = timezone.localdate()
    slots = {}
    for row in LessonSchedule.objects.filter(group_id=group_id, is_active=True, start_date__lte=today,
            end_date__gte=today).order_by('weekday').values('weekday', 'starts_at', 'ends_at', 'room__name'):
        slots.setdefault((row['starts_at'], row['ends_at'], row['room__name']), []).append(WEEKDAYS[row['weekday']])
    info['schedule'] = [dict(days=', '.join(days), starts_at=start, ends_at=end, room=room)
                        for (start, end, room), days in sorted(slots.items(), key=lambda item: item[0][0])]
    # Groups run from single lessons (no weekly schedule) still show when they meet next.
    info['next_lesson'] = None if info['schedule'] else LessonSession.objects.filter(
        group_id=group_id, local_date__gte=today).exclude(status='cancelled').order_by(
        'local_date', 'starts_at').values('local_date', 'starts_at', 'ends_at', 'room__name').first()
    return info


def teacher_student_detail(user, student_id):
    today = timezone.localdate()
    enrollments = Enrollment.objects.filter(
        group__in=current_groups(user), student_id=student_id, join_date__lte=today,
        student__status__in=[Student.Status.ACTIVE, Student.Status.PAUSED],
    ).filter(Q(leave_date__isnull=True) | Q(leave_date__gte=today))
    student = Student.objects.filter(pk=student_id, enrollments__in=enrollments).values(
        'id', 'internal_code', 'full_name', 'status', 'parent_contact', 'parent_contact_name',
    ).first()
    if student is None:
        raise Http404
    if not valid_contact_phone(student['parent_contact']):
        student['parent_contact'] = ''
    student['groups'] = list(enrollments.values('group_id', 'group__name'))
    return student
