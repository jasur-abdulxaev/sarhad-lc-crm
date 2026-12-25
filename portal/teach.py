"""The teacher's part of the Mini App (D66): own groups, attendance and coins.

It adds no rights of its own. The teacher is the ordinary CRM user with the CRM password, and every write goes
through the same locked services as the journal on the website.
"""
import re
from functools import wraps
from urllib.parse import urlencode
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from django.contrib.auth import login, logout
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.timezone import localtime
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
def groups(request):
    """The teacher's first page: every own group is one big button, today's lessons first."""
    today = {}
    for row in _own_lessons(request.user).filter(local_date=lessons.tashkent_today()).annotate(pupils=Count('roster'),
            marked=Count('roster', filter=~Q(roster__mark=Mark.UNMARKED))).order_by('starts_at'):
        today.setdefault(row.group_id, []).append(row)
    rows = selectors.teacher_group_rows(request.user)
    for row in rows:
        row['today'] = today.get(row['id'], [])
        live = [item for item in row['today'] if item.status != 'cancelled']
        row['pupils'], row['marked'] = sum(item.pupils for item in live), sum(item.marked for item in live)
        row['off'], row['ready'] = bool(row['today']) and not live, bool(row['pupils']) and row['marked'] == row['pupils']
    busy = sorted((row for row in rows if row['today']), key=lambda row: row['today'][0].starts_at)
    # Only one button is highlighted: the lesson that waits for its register.
    waiting = next((row['id'] for row in busy if row['pupils'] and not row['ready']), None)
    return _page(request, 'teach_groups', 'groups', busy=busy, other=[row for row in rows if not row['today']], waiting=waiting,
        saved=next((row['name'] for row in rows if row['ready'] and str(row['id']) == request.GET.get('saved')), ''))


def _todays_lesson(request, group_id):
    """Today's lessons of the group and the one on the page: the asked one, else the one going on now."""
    rows = list(_own_lessons(request.user).filter(group_id=group_id, local_date=lessons.tashkent_today()).exclude(
        status='cancelled').order_by('starts_at'))
    if 'lesson' in request.GET:
        asked = _uuid(request.GET['lesson'])
        return rows, next((row for row in rows if row.pk == asked), None)
    now = localtime(timezone=ZoneInfo('Asia/Tashkent')).time()
    return rows, next((row for row in reversed(rows) if row.starts_at <= now), rows[0] if rows else None)


@teacher_required
@require_http_methods(['GET', 'POST'])
def group(request, pk):
    """One list for everything: attendance on a lesson day, coins, and the parents' phone."""
    detail = selectors.teacher_group_detail(request.user, pk)
    rows, lesson = _todays_lesson(request, pk)
    live, error, status = request.headers.get('X-Requested-With') == 'fetch', '', 200
    if request.method == 'POST':
        if lesson is None:  # another day's lesson or another group's: the service refuses it too
            raise Http404
        marks = {key[5:]: value for key, value in request.POST.items() if key.startswith('mark-')}
        if request.POST.get('all'):
            marks = {str(student): Mark.PRESENT for student in lesson.roster.filter(mark=Mark.UNMARKED).values_list('student_id', flat=True)}
        try:
            lesson = lessons.mark_attendance(actor=request.user, session_id=lesson.pk, marks=marks,
                expected_version=int(request.POST.get('version', '')))
        except ValueError:
            error, status = 'Sahifani yangilab, qayta urinib ko‘ring.', 400
        except ValidationError as exc:
            error, status = 'Avval o‘quvchini belgilang.' if not marks else ' '.join(exc.messages), 400
        except Conflict as exc:
            error, status = str(exc), 409
        if live:
            return JsonResponse({'error': error} if error else {'version': lesson.version}, status=status)
        if not error:
            return redirect(f"{reverse('portal:teach')}?saved={pk}" if request.POST.get('done') else _group_url(pk, lesson.pk))
        lesson = _own_lessons(request.user).get(pk=lesson.pk)
    balances = {row['id']: row['coin_balance'] for row in coin_selectors.student_rows(request.user, pk)}
    marks = {item.student_id: item for item in lesson.roster.select_related('student')} if lesson else {}
    pupils = [{'id': row['student_id'], 'name': row['student__full_name'], 'parent': row['student__parent_contact_name'],
               'phone': _uzbek(row['student__parent_contact'])[1], 'paused': row['student__status'] == 'paused'} for row in detail['students']]
    known = {row['id'] for row in pupils}
    pupils += [{'id': item.student_id, 'name': item.student.full_name} for item in marks.values() if item.student_id not in known]
    for row in pupils:
        row['balance'] = balances.get(row['id'])
        row['mark'] = Mark(marks[row['id']].display_mark(marks[row['id']].mark)) if row['id'] in marks else None
    return _page(request, 'teach_group', 'groups', status, group=detail, pupils=sorted(pupils, key=lambda row: row['name']),
        info=selectors.teacher_group_info(request.user, pk), lesson=lesson, lessons=rows, error=error, Mark=Mark,
        total=len(marks), marked=sum(row['mark'] not in (None, Mark.UNMARKED) for row in pupils),
        coins=_done(request), coins_for=next((row['name'] for row in pupils if str(row['id']) == request.GET.get('who')), ''))


def _group_url(group_id, lesson_id=None, **extra):
    query = urlencode({**({'lesson': lesson_id} if lesson_id else {}), **extra})
    return reverse('portal:teach-group', args=[group_id]) + (f'?{query}' if query else '')


def _uzbek(phone):
    """(shown, dialled): 901234567, 998901234567 and +998 (90) 123-45-67 are one Uzbek number. A foreign one stays as written."""
    digits = re.sub(r'\D', '', phone)
    digits = '998' + digits if len(digits) == 9 else digits
    if re.fullmatch(r'998\d{9}', digits):
        return f'+998 {digits[3:5]} {digits[5:8]} {digits[8:10]} {digits[10:]}', f'+{digits}'
    return phone, re.sub(r'[^0-9+]', '', phone)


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
    error, status, amount = '', 200, ''
    if request.method == 'POST':
        # The journal's rule: 5 gives, -3 takes away.
        amount = request.POST.get('amount', '').strip()
        form = JournalCoinForm({'key': request.POST.get('key'), 'student_id': str(student_id), 'amount': amount})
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
                # The next pupil is waiting, so the group's list comes back by itself.
                return redirect(_group_url(group_id, origin, done=number, who=student_id) + f'#n-{student_id}')
        else:
            error = ' '.join(text for texts in form.errors.values() for text in texts)
    parent = next((row for row in selectors.teacher_group_detail(request.user, group_id)['students'] if row['student_id'] == student_id), {})
    phone, dial = _uzbek(parent.get('student__parent_contact', ''))
    return _page(request, 'teach_coins', 'groups', status, pupil=pupil, back=_group_url(group_id, origin), error=error, key=uuid4(), amount=amount[:5],
        phone=phone, dial=dial,
        parent=parent.get('student__parent_contact_name', ''))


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
