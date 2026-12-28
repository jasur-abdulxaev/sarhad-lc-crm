"""Mini App pages of open play (D53)."""
from functools import wraps

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.signing import BadSignature
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from academics.lessons import tashkent_today
from academics.models import Course
from accounts.services import throttled_attempt
from gamification.models import Reward
from . import awards, play, quests, rating as ratings, telegram
from .forms import JoinForm
from .models import Player, Question, Round, TrialRequest
from .views import _context, current_student

COOKIE = 'sarhad_guest'
OUT = 'sarhad_guest_out'  # the guest left, but the phone still knows whose results these are
COOKIE_AGE = 365 * 24 * 60 * 60  # the questions of the first launch are asked once
# A whole class may join from one school Wi-Fi address.
JOIN_LIMITS = {'pair': 60, 'account': 60, 'ip': 60}


def current_guest(request):
    return None if request.COOKIES.get(OUT) else saved_guest(request)


def saved_guest(request):
    """This phone's guest, also after «Chiqish»: a guest has no password, so leaving must not lose the results."""
    try:
        pk, key = request.get_signed_cookie(COOKIE, salt='guest', max_age=COOKIE_AGE).split(':')
        guest = Player.objects.get(pk=pk, session_key=key, student__isnull=True)
    except (KeyError, BadSignature, ValueError, ValidationError, Player.DoesNotExist):
        return None
    if guest.seen_on != tashkent_today():
        guest.seen_on = tashkent_today()
        Player.objects.filter(pk=guest.pk).update(seen_on=guest.seen_on)
        request.renew_guest = guest
    return guest


def former_guest(request):
    """This phone's guest became a pupil: the way in is now the ID and password (D59)."""
    try:
        pk, key = request.get_signed_cookie(COOKIE, salt='guest', max_age=COOKIE_AGE).split(':')
        return Player.objects.filter(pk=pk, session_key=key, student__isnull=False).exists()
    except (KeyError, BadSignature, ValueError, ValidationError):
        return False


def current_player(request):
    student = current_student(request)
    if student:
        return Player.objects.select_related('student').get_or_create(student=student, defaults={'name': student.full_name})[0]
    return current_guest(request)


def player_required(view):
    @wraps(view)
    @never_cache
    def wrapped(request, *args, **kwargs):
        request.player = current_player(request)
        if request.player is None:
            return redirect('portal:join')
        return renewed(request, view(request, *args, **kwargs))
    return wrapped


def renewed(request, response):
    """Once a day the phone's year starts again, so a guest who keeps coming is never asked to join anew."""
    guest = getattr(request, 'renew_guest', None)
    return _remember(response, guest) if guest else response


def context(player, **extra):
    base = _context(player.student, **extra) if player.student_id else {'student': None, 'guest': player, **extra}
    return {**base, 'player': player, 'hearts': play.hearts(player)}


def _remember(response, player):
    response.set_signed_cookie(COOKIE, f'{player.pk}:{player.session_key}', salt='guest', max_age=COOKIE_AGE,
        path='/app/', httponly=True, secure=settings.SESSION_COOKIE_SECURE, samesite='Lax')
    response.delete_cookie(OUT, path='/app/', samesite='Lax')
    return response


def guest_of(init_data):
    return _by_telegram(init_data)[1]


def leave_phone():
    """A guest leaves: usually a pupil or a teacher who took the wrong door."""
    response = redirect(reverse('portal:home') + '?new=1')
    response.set_cookie(OUT, '1', max_age=COOKIE_AGE, path='/app/', httponly=True, secure=settings.SESSION_COOKIE_SECURE, samesite='Lax')
    return response


def _by_telegram(init_data):
    user = telegram.verified_user_id(init_data)
    return user, Player.objects.filter(telegram_id=user, student__isnull=True).first() if user else None


@never_cache
@require_http_methods(['GET', 'POST'])
def join(request):
    from .battle import choose
    from .battle_views import invited_school
    from .invites import came, inviter_of, name_of
    from .teach import current_teacher
    after = 'games' if (request.POST.get('to') or request.GET.get('to')) == 'games' else ''  # where the newcomer was going
    if current_teacher(request):
        return redirect('portal:teach')
    if current_player(request):
        return redirect('portal:battle' if request.GET.get('school') else f'portal:{after or "home"}')
    if request.method == 'GET' and 'new' not in request.GET and former_guest(request):
        return redirect('portal:login')
    school = invited_school(request.POST.get('school') or request.GET.get('school'))
    friend = request.POST.get('friend') or request.GET.get('friend')
    inviter = inviter_of(friend)
    form, status = JoinForm(request.POST or None), 200
    if request.method == 'POST':
        status = 400
        if form.is_valid():
            data = form.cleaned_data
            user, known = _by_telegram(data['init_data'])
            if known:
                return _remember(redirect(f'portal:{after or "home"}'), known)
            made = []

            def create(now):
                # Counted like a failed sign-in on purpose: the limit is for new accounts from one address.
                made.append(Player.objects.create(name=data['name'], phone=data['phone'], age=data['age'], gender=data['gender'],
                    agreed_at=now, telegram_id=user, seen_on=tashkent_today()))

            _, throttled = throttled_attempt('join', request.META.get('REMOTE_ADDR', 'unknown'), create, scope='join', limits=JOIN_LIMITS)
            if made:
                if inviter:
                    came(made[0], inviter)
                if school:
                    choose(made[0], school_id=school.pk)
                return _remember(redirect(f'portal:{after or "practice"}'), made[0])
            if throttled:
                status = 429
                form.add_error(None, 'Hozir juda ko‘p odam qo‘shilyapti. 15 daqiqadan keyin qayta urinib ko‘ring.')
    return render(request, 'portal/join.html', {'form': form, 'student': None, 'tab': 'home', 'child': Player.CHILD, 'school': school,
        'after': after, 'inviter': name_of(inviter) if inviter else '', 'friend': friend}, status=status)


@require_POST
def enter(request):
    """Telegram opened the app: a known guest goes straight in, a new one says who they are.
    The first screen also comes here when a guest who left goes on."""
    known = _by_telegram(request.POST.get('init_data', ''))[1] or saved_guest(request)
    return _remember(redirect('portal:home'), known) if known else redirect(reverse('portal:home') + '?new=1')


def guest_home(request, player):
    board = ratings.overall(player)
    return render(request, 'portal/guest_home.html', context(player, tab='home', streak=play.streak(player), xp=play.total_xp(player),
        quests=quests.today(player), awards=awards.of(player), board=board, subjects=play.subjects(),
        tested=Round.objects.filter(player=player, kind='level', finished_at__isnull=False).exists(),
        rewards=Reward.objects.filter(is_active=True, stock__gt=0).order_by('coin_price')[:2]))


@player_required
@require_GET
def practice_home(request):
    player, rows = request.player, []
    names = dict(Round._meta.get_field('grade').choices)
    today = {row.course_id: row for row in Round.objects.filter(player=player, kind='level', day=tashkent_today())}
    known = set(Round.objects.filter(player=player, kind__in=dict(Round.KINDS), finished_at__isnull=False).order_by().values_list('course', flat=True))
    for course in play.subjects():
        rows.append({'course': course, 'level': names[play.skill(player, course)] if course.pk in known else '', 'test': today.get(course.pk)})
    return render(request, 'portal/practice.html', context(player, tab='home', rows=rows, day_limit=play.XP_DAY, free_perfect=play.FREE_PERFECT, size=play.SIZE,
        test_size=play.TEST_SIZE, first=not Round.objects.filter(player=player).exists()))


@player_required
@require_POST
def begin(request, pk, kind):
    if kind not in dict(Round.KINDS):
        raise Http404
    course = get_object_or_404(Course, pk=pk, is_active=True)
    try:
        return redirect('portal:round', pk=play.start(request.player, course, kind).pk)
    except ValidationError as exc:
        if getattr(exc, 'code', '') == 'lives':
            return redirect('portal:premium')
        return render(request, 'portal/practice.html', context(request.player, tab='home', rows=[], error=' '.join(exc.messages)), status=400)


@player_required
@require_http_methods(['GET', 'POST'])
def round_page(request, pk):
    row = get_object_or_404(Round.objects.select_related('course'), pk=pk, player=request.player, kind__in=dict(Round.KINDS))
    judged, error, status = None, '', 200
    if request.method == 'POST':
        try:
            position = int(request.POST.get('position', ''))
            row = play.answer(player=request.player, round_id=row.pk, position=position, choice=int(request.POST.get('choice', '0')))
            judged = position if row.kind == 'practice' else None  # the test never says "wrong"
            request.player.refresh_from_db()
        except ValueError:
            error, status = 'Javoblardan birini tanlang.', 400
        except ValidationError as exc:
            error, status = ' '.join(exc.messages), 400
    questions = play.questions_of(row)
    position = judged if judged is not None else len(row.answers)
    data = context(request.player, tab='home', row=row, error=error, xp_right=play.XP_RIGHT)
    if judged is None and row.finished_at:
        if row.kind == 'level':
            asked = TrialRequest.objects.filter(player=request.player, course=row.course, status__in=['new', 'called']).first()
            data.update(result=play.result(row), asked=asked, grades=Question.GRADES)
            return render(request, 'portal/result.html', data, status=status)
        data.update(streak=play.streak(request.player), xp=play.total_xp(request.player), board=ratings.overall(request.player),
            answers=[{'question': question, 'right': item[1], 'text': question.options[question.answer - 1][2]}
                for question, item in zip(questions, row.answers, strict=True)])
        return render(request, 'portal/round_done.html', data, status=status)
    total = play.TEST_SIZE if row.kind == 'level' else len(row.questions)
    marks = [('is-now' if row.kind == 'level' else 'is-right' if item[1] else 'is-wrong') for item in row.answers]
    data.update(question=questions[position], position=position, number=position + 1, total=total,
        steps=marks + (['is-now'] if len(marks) < total and judged is None else []) + [''] * (total - len(marks) - (judged is None and len(marks) < total)),
        judged=row.answers[position] if judged is not None else None, last=bool(row.finished_at))
    return render(request, 'portal/play.html', data, status=status)


@player_required
@require_POST
def trial(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    try:
        asked = play.ask_trial(request.player, course, request.POST.get('group'))
    except ValidationError as exc:
        return render(request, 'portal/premium.html', context(request.player, tab='profile', error=' '.join(exc.messages)), status=400)
    return render(request, 'portal/trial.html', context(request.player, tab='home', asked=asked))


@player_required
@require_GET
def premium(request):
    asked = TrialRequest.objects.filter(player=request.player, status__in=['new', 'called']).select_related('course')
    return render(request, 'portal/premium.html', context(request.player, tab='profile', subjects=play.subjects(), asked=asked,
        right=quests.today(request.player)['right']))


def guest_rating(request, player):
    by = request.GET.get('by')
    if by == 'games':
        from .game_views import rating_page
        return rating_page(request, player, context(player))
    return render(request, 'portal/rating.html', context(player, tab='rating', by=by if by in ('group', 'course') else 'all',
        locked=by in ('group', 'course'), rating=ratings.overall(player), open_top=ratings.OPEN_TOP))


def guest_profile(request, player):
    return render(request, 'portal/guest_profile.html', context(player, tab='profile', streak=play.streak(player), xp=play.total_xp(player),
        awards=awards.of(player), asked=TrialRequest.objects.filter(player=player).select_related('course', 'group')[:3]))


def guest_friends(request, player):
    from .invites import link_of
    return render(request, 'portal/friends.html', context(player, tab='profile', link=link_of(request, player)))


def guest_badges(request, player):
    return render(request, 'portal/badges.html', context(player, tab='profile', awards=awards.of(player)))


def guest_streak(request, player):
    return render(request, 'portal/streak.html', context(player, tab='profile', streak=play.streak(player), size=play.SIZE,
        correct=play.XP_RIGHT, finish=play.XP_FINISH['practice'], rewards=[]))


def guest_reminders(request, player):
    Player.objects.filter(pk=player.pk).update(reminders_off_at=None if request.POST.get('on') == '1' else timezone.now())
    return redirect('portal:profile')
