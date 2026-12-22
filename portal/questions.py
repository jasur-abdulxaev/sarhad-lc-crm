"""Question bank (D49, D51): the subject's teacher writes and approves questions, management only reads."""
import random

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from academics.lessons import tashkent_today
from academics.models import AuditEvent, Course, TeachingAssignment
from accounts.models import User
from accounts.policies import is_management
from .forms import QuestionForm
from .models import Question

PAGE = 20


def taught_courses(user):
    """The subjects this teacher teaches now. Management does not know every subject, so it cannot write here."""
    if not user.is_authenticated or not user.is_active or user.role != User.Role.TEACHER:
        raise PermissionDenied
    today = tashkent_today()
    return Course.objects.filter(group__status='active', group__assignments__in=user.teaching_assignments.filter(
        start_date__lte=today).filter(Q(end_date__isnull=True) | Q(end_date__gte=today))).distinct()


def teachers_of(course):
    today = tashkent_today()
    return User.objects.filter(is_active=True, role=User.Role.TEACHER, teaching_assignments__in=TeachingAssignment.objects.filter(
        group__course=course, group__status='active', start_date__lte=today).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=today))).distinct().order_by('last_name', 'first_name')


def read_bank(lines):
    """`level | question | right | wrong | wrong | wrong | note` lines; the right answer is spread evenly over A-D."""
    rows, places = [], []
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [part.strip() for part in line.split(' | ')]
        if len(parts) != 7 or parts[0] not in ('1', '2', '3', '4', '5') or not all(parts[:6]) or len(set(parts[2:6])) != 4:
            raise ValidationError(f'{number}-qator noto‘g‘ri yozilgan.')
        if not places:
            places = random.sample([1, 2, 3, 4], 4)
        answer = places.pop()
        options = parts[3:6]
        options.insert(answer - 1, parts[2])
        grade = int(parts[0])
        rows.append({'grade': grade, 'level': Question.LEVEL_OF_GRADE[grade], 'text': parts[1], 'answer': answer, 'explanation': parts[6],
            **{f'option_{place}': option for place, option in enumerate(options, 1)}})
    return rows


@login_required
@require_GET
def index(request):
    can_edit = not is_management(request.user)
    courses = taught_courses(request.user) if can_edit else Course.objects.filter(is_active=True)
    courses = list(courses.order_by('name'))
    chosen = next((course for course in courses if str(course.pk) == request.GET.get('course')), None)
    if chosen is None and courses:
        waiting = set(Question.objects.filter(course__in=courses, status='draft').values_list('course_id', flat=True))
        chosen = next((course for course in courses if course.pk in waiting), courses[0])
    state = request.GET.get('state')
    if state not in Question.Status.values:
        state = 'draft'
    rows = Question.objects.filter(course=chosen)
    counts = rows.aggregate(**{value: Count('pk', filter=Q(status=value)) for value in Question.Status.values})
    return render(request, 'portal/questions.html', {'courses': courses, 'chosen': chosen, 'state': state, 'counts': counts,
        'can_edit': can_edit, 'teachers': [] if can_edit or not chosen else teachers_of(chosen),
        'page': Paginator(rows.filter(status=state), PAGE).get_page(request.GET.get('page'))})


@login_required
@require_http_methods(['GET', 'POST'])
def edit(request, pk=None):
    courses = taught_courses(request.user)
    question = get_object_or_404(Question, pk=pk, course__in=courses) if pk else None
    initial = {'course': request.GET.get('course')} if not pk else None
    form = QuestionForm(request.POST or None, instance=question, courses=courses, initial=initial)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            row = form.save(commit=False)
            row.set_grade(row.grade)
            # The teacher of the subject is the reviewer, so saving is the approval. An archived question stays hidden.
            if row.status != Question.Status.ARCHIVED:
                row.status, row.approved_by = Question.Status.APPROVED, request.user
            row.version += 1 if pk else 0
            row.save()
            _log(request.user, 'question.changed' if pk else 'question.created', row)
        messages.success(request, 'Savol saqlandi.' + (' O‘quvchilarga chiqadi.' if row.status == 'approved' else ' U arxivda turibdi.'))
        return redirect(f"{reverse('portal:questions')}?course={row.course_id}")
    back = f"{reverse('portal:questions')}?course={question.course_id}" if question else reverse('portal:questions')
    return render(request, 'academics/form.html', {'form': form, 'title': 'Savolni tahrirlash' if pk else 'Yangi savol',
        'back': back, 'guidance_title': 'Yaxshi savol', 'guidance_text': 'Bitta aniq to‘g‘ri javob bo‘lsin, qolgan uchtasi '
        'ishonarli, lekin aniq noto‘g‘ri bo‘lsin. Izoh javobdan keyin o‘quvchiga ko‘rinadi.'}, status=400 if form.errors else 200)


@login_required
@require_POST
def decide(request):
    """Approve or archive the ticked questions of one page."""
    status = {'approve': Question.Status.APPROVED, 'archive': Question.Status.ARCHIVED}.get(request.POST.get('action'))
    course = get_object_or_404(taught_courses(request.user), pk=request.POST.get('course'))
    if status is None:
        raise PermissionDenied
    with transaction.atomic():
        rows = list(Question.objects.select_for_update().filter(course=course, pk__in=request.POST.getlist('ids')[:PAGE]).exclude(status=status))
        for row in rows:
            row.status = status
            row.approved_by = request.user if status == Question.Status.APPROVED else None
            row.version += 1
            row.save(update_fields=['status', 'approved_by', 'version', 'updated_at'])
            _log(request.user, f'question.{status}', row)
    if rows:
        messages.success(request, f'{len(rows)} ta savol ' + ('tasdiqlandi.' if status == 'approved' else 'arxivlandi.'))
    else:
        messages.error(request, 'Kamida bitta savolni belgilang.')
    return redirect(f"{reverse('portal:questions')}?course={course.pk}")


def _log(actor, action, row):
    AuditEvent.objects.create(actor=actor, action=action, entity='question', entity_id=row.pk, changes={'status': row.status})
