import json
from datetime import timedelta
from functools import wraps
from hmac import compare_digest

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.core.signing import BadSignature
from django.http import Http404, HttpResponse, JsonResponse
from django.db.models import Case, When
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from accounts.policies import management_required
from academics.lessons import tashkent_today
from academics.models import Group, Student
from gamification.models import CoinEntry, CoinWallet, Redemption, Reward
from . import awards, contests, leave, practice, quests, rating as ratings, services, teach, telegram
from .forms import FeedbackForm, OrderForm, PasswordForm, SignInForm, TeacherSignInForm
from .models import Feedback, RewardPhoto, StudentAccess

# A signed cookie of its own: a pupil is never request.user, and staff sessions stay separate.
COOKIE = 'sarhad_student'
COOKIE_AGE = 30 * 24 * 60 * 60
DAILY_FEEDBACK = 3


def current_student(request):
    try:
        pk, key = request.get_signed_cookie(COOKIE, salt='portal', max_age=COOKIE_AGE).split(':')
        access = StudentAccess.objects.select_related('student').get(pk=pk, session_key=key)
    except (KeyError, BadSignature, ValueError, ValidationError, StudentAccess.DoesNotExist):
        return None
    return access.student


def student_required(view):
    @wraps(view)
    @never_cache
    def wrapped(request, *args, **kwargs):
        request.student = current_student(request)
        if request.student is None:
            return redirect('portal:login')
        return view(request, *args, **kwargs)
    return wrapped


def guest_page(name):
    """The same address shows a guest the guest's own page (D53)."""
    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            from . import play_views
            guest = None if current_student(request) else play_views.current_guest(request)
            return play_views.renewed(request, never_cache(getattr(play_views, name))(request, guest)) if guest else view(request, *args, **kwargs)
        return wrapped
    return decorate


def _balance(student):
    return max(CoinWallet.objects.filter(pk=student.pk).values_list('balance', flat=True).first() or 0, 0)


def _context(student, **extra):
    if student is None:
        return {'student': None, **extra}
    return {'student': student, 'balance': _balance(student), 'freeze_ends': services.freeze_ends(student), **extra}


@never_cache
@require_GET
def home(request):
    from .play_views import current_guest, current_player, former_guest, guest_home, renewed, saved_guest
    if teach.current_teacher(request):
        return redirect('portal:teach')
    student = current_student(request)
    if student is None:
        guest = current_guest(request)
        if guest is None and former_guest(request) and 'new' not in request.GET:
            return redirect('portal:login')
        return renewed(request, guest_home(request, guest)) if guest else render(request, 'portal/start.html',
            {'start': True, 'asked': 'new' in request.GET, 'saved': saved_guest(request)})
    quiz = practice.today_quiz(student)
    player = current_player(request)
    group = next(iter(ratings.scopes(student, 'group')), None)
    board = ratings.rating(student, 'group', group[0]) if group else None
    return render(request, 'portal/home.html', _context(student, tab='home', quests=quests.today(player), quiz=quiz,
        streak=practice.streak(student),
        answered=quiz.answers.filter(choice__isnull=False).count() if quiz else 0, size=practice.SIZE,
        xp=practice.total_xp(student), contests=contests.current(student),
        lesson=practice.next_lesson(student), today=tashkent_today(), awards=awards.of(player),
        group=group, top=[row for row in board['rows'][:3] if row['score'] > 0] if board else []))


@student_required
@require_http_methods(['GET', 'POST'])
def quiz(request):
    error, judged, status = '', None, 200
    if request.method == 'POST':
        try:
            judged = practice.answer(student=request.student, answer_id=int(request.POST.get('answer', '')),
                choice=int(request.POST.get('choice', '0')))
        except ValueError:
            error, status = 'Javoblardan birini tanlang.', 400
        except ValidationError as exc:
            error, status = ' '.join(exc.messages), 400
    current = practice.start(request.student)
    rows = list(current.answers.select_related('question')) if current else []
    row = judged or next((row for row in rows if row.choice is None), None)
    context = _context(request.student, tab='home', quiz=current, rows=rows, row=row, judged=judged, error=error,
        last=judged and all(item.choice is not None for item in rows))
    if current and row is None:
        context.update(streak=practice.streak(request.student), xp=practice.total_xp(request.student))
    return render(request, 'portal/quiz.html', context, status=status)


@require_GET
@guest_page('guest_badges')
@student_required
def badges(request):
    from .play_views import current_player
    return render(request, 'portal/badges.html', _context(request.student, tab='profile', awards=awards.of(current_player(request))))


@never_cache
@require_GET
def shop(request):
    student = current_student(request)
    from . import play
    from .play_views import current_guest
    guest = None if student else current_guest(request)
    context = _context(student, tab='shop', guest=guest, hearts=guest and play.hearts(guest))
    rewards = list(Reward.objects.filter(is_active=True).order_by('coin_price', 'name').values(
        'id', 'name', 'coin_price', 'photo__updated_at'))
    for reward in rewards:
        reward['missing'] = max(reward['coin_price'] - context['balance'], 0) if student else None
        reward['percent'] = min(context['balance'] * 100 // reward['coin_price'], 100) if student else 0
    return render(request, 'portal/shop.html', {**context, 'rewards': rewards})


def _remember(response, access):
    response.set_signed_cookie(COOKIE, f'{access.pk}:{access.session_key}', salt='portal', max_age=COOKIE_AGE,
        path='/app/', httponly=True, secure=settings.SESSION_COOKIE_SECURE, samesite='Lax')
    return response


@student_required
@require_http_methods(['GET', 'POST'])
def password(request):
    form, status = PasswordForm(request.POST or None), 200
    if request.method == 'POST' and form.is_valid():
        try:
            access, throttled = services.change_password(student=request.student, old=form.cleaned_data['old'],
                new=form.cleaned_data['new'], ip=request.META.get('REMOTE_ADDR', 'unknown'))
        except ValidationError as exc:
            form.add_error('new', exc)
        else:
            if access:
                messages.success(request, 'Parol o‘zgardi')
                return _remember(redirect('portal:profile'), access)
            form.add_error('old', 'Juda ko‘p urinish bo‘ldi. 15 daqiqadan keyin qayta urinib ko‘ring.' if throttled else 'Hozirgi parol noto‘g‘ri.')
            status = 429 if throttled else 200
    return render(request, 'portal/password.html', _context(request.student, tab='profile', form=form,
        login=services.login_of(request.student)), status=status)


@never_cache
@require_http_methods(['GET', 'POST'])
def sign_in(request):
    from . import enrol, play_views
    who = 'teacher' if request.GET.get('who') == 'teacher' else ''
    if teach.current_teacher(request):
        return redirect('portal:teach')
    if who and request.user.is_authenticated and request.user.role == request.user.Role.TEACHER:
        request.session[teach.FLAG] = True  # already signed in on the website in this browser
        return redirect('portal:teach')
    form = (TeacherSignInForm if who else SignInForm)(request.POST or None)
    status = 200
    username = teach.login_name(form.cleaned_data['code']) if request.method == 'POST' and form.is_valid() else None
    if username:
        # One door: a teacher who took the pupils' form still lands in the right place.
        entered, throttled = teach.sign_in(request, username, form.cleaned_data['password'])
        if entered:
            return redirect('portal:teach')
    elif request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        access, throttled = services.sign_in(code=data['code'], password=data['password'],
            ip=request.META.get('REMOTE_ADDR', 'unknown'), telegram_id=telegram.verified_user_id(data['init_data']))
        if access:
            # Also a guest who left to come in by the right door: the results follow the pupil.
            guest = play_views.saved_guest(request) or play_views.guest_of(data['init_data'])
            if guest and enrol.same_person(guest, access.student):
                try:
                    enrol.link(guest_id=guest.pk, student=access.student)
                except ValidationError:
                    pass  # management can still join them by hand
            return _remember(redirect('portal:home'), access)
    if request.method == 'POST' and form.is_valid():
        status = 429 if throttled else 200
        form.add_error(None, 'Juda ko‘p urinish bo‘ldi. 15 daqiqadan keyin qayta urinib ko‘ring.' if throttled
            else 'Login yoki parol noto‘g‘ri.')
    return render(request, 'portal/login.html', {'form': form, 'student': None, 'tab': 'coins', 'who': who, 'start': True,
        'former': play_views.former_guest(request)}, status=status)


@require_POST
def sign_out(request):
    if teach.current_teacher(request):
        return teach.sign_out(request)
    student = current_student(request)
    if student is None:
        from .play_views import leave_phone
        return leave_phone()
    if student:
        StudentAccess.objects.filter(pk=student.pk).update(telegram_id=None)  # no more messages to this phone
    response = redirect('portal:home')
    response.delete_cookie(COOKIE, path='/app/', samesite='Lax')
    return response


@student_required
@require_GET
def coins(request):
    entries = CoinEntry.objects.filter(wallet_id=request.student.pk).values(
        'amount', 'kind', 'created_at', 'group__name', 'category_name', 'redemption__reward_name', 'reason')
    orders = Redemption.objects.filter(entry__wallet_id=request.student.pk).order_by('-created_at').values(
        'reward_name', 'unit_price', 'quantity', 'created_at', 'order__pk', 'order__delivered_at', 'entry__reversal__pk')[:20]
    return render(request, 'portal/coins.html', _context(request.student, orders=orders,
        page=Paginator(entries, 30).get_page(request.GET.get('page'))))


def _choice(request, by):
    """The pupil's own groups or subjects, and the one to show; anything else falls back to the first."""
    scopes = ratings.scopes(request.student, by)
    return scopes, next((scope for scope in scopes if str(scope[0]) == request.GET.get('id')), scopes[0] if scopes else None)


@require_GET
@guest_page('guest_rating')
@student_required
def rating(request):
    by = request.GET.get('by') if request.GET.get('by') in ('course', 'all') else 'group'
    from .play_views import current_player
    if request.GET.get('by') == 'games':
        from .game_views import rating_page
        return rating_page(request, current_player(request), _context(request.student))
    if by == 'all':
        return render(request, 'portal/rating.html', _context(request.student, tab='rating', by=by,
            rating=ratings.overall(current_player(request)), open_top=ratings.OPEN_TOP))
    scopes, chosen = _choice(request, by)
    return render(request, 'portal/rating.html', _context(request.student, tab='rating', by=by, scopes=scopes, chosen=chosen,
        month=tashkent_today(), rating=ratings.rating(request.student, by, chosen[0]) if chosen else None))


@student_required
@require_GET
def league(request):
    scopes, chosen = _choice(request, 'course')
    rows = ratings.league(request.student, chosen[0]) if chosen else []
    last = ratings.league(request.student, chosen[0], last_week=True) if chosen else []
    return render(request, 'portal/league.html', _context(request.student, tab='profile', scopes=scopes, chosen=chosen, rows=rows,
        smallest=ratings.LEAGUE_MIN, winners=[row['name'] for row in last if row['rank'] == 1 and row['score'] > 0]))


@require_GET
@guest_page('guest_profile')
@student_required
def profile(request):
    student = request.student
    from . import faces, invites
    from .play_views import current_player
    return render(request, 'portal/profile.html', _context(student, tab='profile', face=faces.pupil_url(student), invite_amount=invites.amount(), groups=ratings.scopes(student, 'group'),
        courses=ratings.scopes(student, 'course'), xp=practice.total_xp(student), streak=practice.streak(student),
        awards=awards.of(current_player(request)), access=student.access, login=services.login_of(student)))


@require_GET
@guest_page('guest_streak')
@student_required
def streak(request):
    rewards = [{'days': days, 'xp': xp} for days, xp in practice.STREAK_XP.items()]
    return render(request, 'portal/streak.html', _context(request.student, tab='profile', streak=practice.streak(request.student),
        rewards=rewards, size=practice.SIZE, correct=practice.XP_CORRECT, finish=practice.XP_FINISH))


@require_POST
@guest_page('guest_reminders')
@student_required
def reminders(request):
    StudentAccess.objects.filter(pk=request.student.pk).update(
        reminders_off_at=None if request.POST.get('on') == '1' else timezone.now())
    return redirect('portal:profile')


@student_required
@require_http_methods(['GET', 'POST'])
def feedback(request):
    form = FeedbackForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        if Feedback.objects.filter(student=request.student, created_at__gte=timezone.now() - timedelta(days=1)).count() >= DAILY_FEEDBACK:
            form.add_error(None, 'Bugun yetarlicha yozdingiz. Ertaga yana yozishingiz mumkin.')
        else:
            Feedback.objects.create(student=request.student, text=form.cleaned_data['text'])
            return redirect(f"{reverse('portal:feedback')}?sent=1")
    return render(request, 'portal/feedback.html', _context(request.student, tab='profile', form=form),
        status=400 if form.errors else 200)


@management_required
@require_GET
def feedback_list(request):
    rows = Feedback.objects.select_related('student').order_by(Case(When(seen_at__isnull=True, then=0), default=1), '-created_at', '-pk')
    return render(request, 'portal/messages.html', {'page': Paginator(rows, 30).get_page(request.GET.get('page'))})


@management_required
@require_POST
def feedback_seen(request, pk):
    get_object_or_404(Feedback, pk=pk)
    Feedback.objects.filter(pk=pk, seen_at__isnull=True).update(seen_at=timezone.now())
    return redirect('portal:messages')


@student_required
@require_http_methods(['GET', 'POST'])
def order(request, pk):
    reward = get_object_or_404(Reward.objects.filter(is_active=True), pk=pk)
    form = OrderForm(request.POST if request.method == 'POST' else None)
    error, status = '', 200
    if request.method == 'POST':
        status = 400
        error = 'Sahifani yangilab, qayta urinib ko‘ring.'
        if form.is_valid():
            try:
                services.order_reward(student_id=request.student.pk, reward_id=pk, key=form.cleaned_data['key'])
            except ValidationError as exc:
                error = ' '.join(exc.messages)
            else:
                return redirect(reverse('portal:coins') + '?ordered=1')
        form = OrderForm()
    context = _context(request.student, tab='shop')
    left = context['balance'] - reward.coin_price
    return render(request, 'portal/order.html', {**context, 'reward': reward, 'form': form, 'error': error,
        'left': left, 'missing': -left, 'photo': RewardPhoto.objects.filter(pk=pk).values_list('updated_at', flat=True).first(),
        'can_order': left >= 0 and request.student.status == Student.Status.ACTIVE}, status=status)


@require_GET
def photo(request, pk):
    row = get_object_or_404(RewardPhoto.objects.filter(reward__is_active=True), pk=pk)
    response = HttpResponse(bytes(row.image), content_type='image/jpeg')
    # The address carries the time of the last change, so a new photo gets a new address.
    known = request.GET.get('v') == str(int(row.updated_at.timestamp()))
    response['Cache-Control'] = 'public, max-age=31536000, immutable' if known else 'public, max-age=86400'
    return response


@management_required
@never_cache
@require_POST
def give_access(request, pk):
    get_object_or_404(Student, pk=pk)
    try:
        student, password = services.give_access(actor=request.user, student_id=pk)
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
        return redirect('academics:detail', kind='students', pk=pk)
    return render(request, 'portal/access.html', {'student': student, 'cards': _cards([(student, password)])})


def _cards(given):
    return [{'student': student, 'login': services.login_of(student), 'password': password} for student, password in given]


@management_required
@never_cache
@require_http_methods(['GET', 'POST'])
def group_access(request, pk):
    """Passwords for a whole group at once, printed as cards to cut out (D70)."""
    group = get_object_or_404(Group, pk=pk)
    cards = _cards(services.give_group_access(actor=request.user, group=group)) if request.method == 'POST' else []
    pupils = services.group_pupils(group)
    return render(request, 'portal/access.html', {'group': group, 'cards': cards, 'pupils': pupils,
        'waiting': sum(not hasattr(student, 'access') for student in pupils)})


@management_required
@require_POST
def deliver(request, pk):
    get_object_or_404(Redemption, pk=pk, order__isnull=False)
    try:
        services.deliver(actor=request.user, order_id=pk)
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    else:
        messages.success(request, 'Sovg‘a topshirildi deb belgilandi.')
    return redirect('coins:redemptions')


@csrf_exempt
@require_POST
def webhook(request):
    given = request.headers.get('X-Telegram-Bot-Api-Secret-Token', '')
    if not settings.TELEGRAM_BOT_TOKEN or not compare_digest(given.encode(), telegram.webhook_secret().encode()):
        raise Http404
    try:
        message = json.loads(request.body).get('message') or {}
        chat = message['chat']
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({})
    if chat.get('type') != 'private':
        return JsonResponse({})
    # Telegram accepts the reply as the webhook response, so no extra request is needed.
    from .alerts import bot_reply
    reply = bot_reply(message) or leave.bot_reply(message)
    if reply:
        return JsonResponse({'method': 'sendMessage', 'chat_id': chat.get('id'), **reply})
    return JsonResponse({'method': 'sendMessage', 'chat_id': chat.get('id'),
        'text': 'Assalomu alaykum! Bu Sarhad LC ilovasi.\n\nDarajangizni bepul aniqlang, savol yeching va umumiy reytingda '
                'ko‘tariling. Sarhad o‘quvchilari coin yig‘ib, sovg‘a oladi.',
        'reply_markup': {'inline_keyboard': [[{'text': '🏔 Ilovani ochish',
            'web_app': {'url': request.build_absolute_uri(reverse('portal:home'))}}]]}})
