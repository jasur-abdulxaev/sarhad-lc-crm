"""The teacher's part of the Mini App (D66): today's lessons, attendance, coins and own groups.

It adds no rights of its own. The teacher is the ordinary CRM user with the CRM password, and every write goes
through the same locked services as the journal on the website.
"""
from functools import wraps
from uuid import UUID, uuid4

from django.contrib.auth import login, logout
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from academics import lessons, selectors
from academics.models import SessionRoster
from academics.services import Conflict
from accounts.models import User
from accounts.services import attempt_login
from gamification import selectors as coin_selectors, services as coin_services
from gamification.forms import JOURNAL_DEDUCTION_REASON, JournalCoinForm

FLAG = 'app_teacher'  # this phone works as a teacher; a website session alone does not turn the app over
SESSION_AGE = 30 * 24 * 60 * 60  # like a pupil's sign-in; blocking or a new password ends it at once
Mark = SessionRoster.Mark


def current_teacher(request):
    user = request.user
    return user if user.is_authenticated and user.role == User.Role.TEACHER and request.session.get(FLAG) else None


def teacher_required(view):
    @wraps(view)
    @never_cache
    def wrapped(request, *args, **kwargs):
        if current_teacher(request) is None:
            return redirect(reverse('portal:login') + '?who=teacher')
        return view(request, *args, **kwargs)
    return wrapped


def login_name(typed):
    """The teacher's exact login, or None. A phone keyboard likes to turn letters into capitals."""
    typed = typed.strip()
    names = list(User.objects.filter(role=User.Role.TEACHER, username__iexact=typed).values_list('username', flat=True)[:5])
    return typed if typed in names else names[0] if len(names) == 1 else None


def sign_in(request, username, password):
    """Returns (signed in, throttled); shares the website's limits on wrong passwords."""
    user, throttled = attempt_login(request, username, password)
    if user is None or user.role != User.Role.TEACHER:
        return False, throttled
    login(request, user)
    request.session['account_version'] = user.session_version
    request.session[FLAG] = True
    request.session.set_expiry(SESSION_AGE)
    return True, False


def sign_out(request):
    logout(request)
    return redirect('portal:home')


def _page(request, template, tab, status=200, **extra):
    return render(request, f'portal/{template}.html', {'teacher': request.user, 'tab': tab, **extra}, status=status)


def _own_lessons(user):
    return lessons.visible_sessions(user).select_related('group', 'room')


@teacher_required
@require_GET
def today(request):
    day = lessons.tashkent_today()
    rows = _own_lessons(request.user).filter(local_date=day).annotate(pupils=Count('roster'),
        marked=Count('roster', filter=~Q(roster__mark=Mark.UNMARKED))).order_by('starts_at')
    upcoming = None if rows else _own_lessons(request.user).filter(local_date__gt=day).exclude(
        status='cancelled').order_by('local_date', 'starts_at').first()
    return _page(request, 'teach_today', 'today', day=day, lessons=rows, upcoming=upcoming)


@teacher_required
@require_http_methods(['GET', 'POST'])
def lesson(request, pk):
    # Only today's lessons: the service refuses other days for a teacher anyway.
    row = get_object_or_404(_own_lessons(request.user).filter(local_date=lessons.tashkent_today()).exclude(status='cancelled'), pk=pk)
    live, error, status = request.headers.get('X-Requested-With') == 'fetch', '', 200
    if request.method == 'POST':
        marks = {key[5:]: value for key, value in request.POST.items() if key.startswith('mark-')}
        if request.POST.get('all'):
            marks = {str(student): Mark.PRESENT for student in row.roster.filter(mark=Mark.UNMARKED).values_list('student_id', flat=True)}
        try:
            row = lessons.mark_attendance(actor=request.user, session_id=pk, marks=marks,
                expected_version=int(request.POST.get('version', '')))
        except ValueError:
            error, status = 'Sahifani yangilab, qayta urinib ko‘ring.', 400
        except ValidationError as exc:
            error, status = 'Avval o‘quvchini belgilang.' if not marks else ' '.join(exc.messages), 400
        except Conflict as exc:
            error, status = str(exc), 409
        if live:
            return JsonResponse({'error': error} if error else {'version': row.version}, status=status)
        if not error:
            return redirect('portal:teach-lesson', pk=pk)
    row = _own_lessons(request.user).get(pk=pk)
    balances = {pupil['id']: pupil['coin_balance'] for pupil in coin_selectors.student_rows(request.user, row.group_id)}
    roster = [{'id': item.student_id, 'name': item.student.full_name, 'mark': Mark(item.display_mark(item.mark)),
               'balance': balances.get(item.student_id)}
              for item in row.roster.select_related('student').order_by('student__full_name')]
    return _page(request, 'teach_lesson', 'today', status, lesson=row, roster=roster, error=error, Mark=Mark,
        coins=_done(request), coins_for=next((item['name'] for item in roster if str(item['id']) == request.GET.get('who')), ''),
        marked=sum(item['mark'] != Mark.UNMARKED for item in roster))


@teacher_required
@require_GET
def groups(request):
    return _page(request, 'teach_groups', 'groups', groups=selectors.teacher_group_rows(request.user))


@teacher_required
@require_GET
def group(request, pk):
    detail = selectors.teacher_group_detail(request.user, pk)
    balances = {row['id']: row['coin_balance'] for row in coin_selectors.student_rows(request.user, pk)}
    pupils = [{'id': row['student_id'], 'name': row['student__full_name'], 'parent': row['student__parent_contact_name'],
               'phone': row['student__parent_contact'], 'balance': balances.get(row['student_id'])} for row in detail['students']]
    return _page(request, 'teach_group', 'groups', group=detail, pupils=pupils, info=selectors.teacher_group_info(request.user, pk),
        lesson=_own_lessons(request.user).filter(group_id=pk, local_date=lessons.tashkent_today()).exclude(
            status='cancelled').order_by('starts_at').first())


def _done(request):
    """The change just made, only for the message on the page: (given, taken)."""
    value = request.GET.get('done', '')
    number = int(value) if value.lstrip('-').isdecimal() and len(value) < 5 else 0
    return {'given': max(number, 0), 'taken': max(-number, 0)}


def _uuid(value):
    try:
        return UUID(value or '')
    except ValueError:
        return None


@teacher_required
@require_http_methods(['GET', 'POST'])
def coins(request, group_id, student_id):
    pupil = get_object_or_404(coin_selectors.student_rows(request.user, group_id), pk=student_id)
    origin = _uuid(request.GET.get('lesson'))
    error, status = '', 200
    if request.method == 'POST':
        # A phone's number pad has no minus, so taking away is a button of its own.
        amount = request.POST.get('preset') or request.POST.get('amount', '').strip().lstrip('+-')
        form = JournalCoinForm({'key': request.POST.get('key'), 'student_id': str(student_id),
            'amount': f'-{amount}' if request.POST.get('do') == 'take' else amount})
        form.fields['student_id'].choices = [(str(student_id), pupil['full_name'])]
        status = 400
        if form.is_valid():
            number, key = form.cleaned_data['amount'], form.cleaned_data['key']
            shared = dict(actor=request.user, group_id=group_id, student_id=str(student_id), key=key)
            try:
                if number < 0:
                    coin_services.deduct(amount=-number, reason=JOURNAL_DEDUCTION_REASON, **shared)
                else:
                    coin_services.award(amount=number, **shared)
            except ValidationError as exc:
                error = ' '.join(exc.messages)
            except Conflict as exc:
                error, status = str(exc), 409
            else:
                # In a lesson the next pupil is waiting, so the register comes back by itself.
                return redirect(reverse('portal:teach-lesson', args=[origin]) + f'?done={number}&who={student_id}#n-{student_id}' if origin
                    else reverse('portal:teach-coins', args=[group_id, student_id]) + f'?done={number}')
        else:
            error = ' '.join(text for texts in form.errors.values() for text in texts)
    return _page(request, 'teach_coins', 'today' if origin else 'groups', status, pupil=pupil, group_id=group_id, origin=origin,
        error=error, key=uuid4(), **_done(request))


@teacher_required
@require_GET
def profile(request):
    rows = selectors.teacher_group_rows(request.user)
    return _page(request, 'teach_profile', 'me', name=request.user.get_full_name() or request.user.username,
        subjects=sorted({row['course__name'] for row in rows}), groups=len(rows), pupils=sum(row['member_count'] for row in rows))


@teacher_required
@require_GET
def pay(request):
    """Money has a page of its own: pupils see the teacher's phone during a lesson."""
    from reporting.teacher_pay import overview
    return _page(request, 'teach_pay', 'me', pay=overview(request.user, lessons.tashkent_today().replace(day=1)))
