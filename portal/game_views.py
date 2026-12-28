"""Mini App pages of the small games (D55)."""
import json
import uuid

from django.core.exceptions import ValidationError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from academics.models import Course
from . import games, howto, play, quests
from .models import Question, Round
from .play_views import context, current_player, player_required

# The small sign of each game on the list.
SIGN = {games.WORD: 'A?', games.FIND: 'a×', games.BUILDING: 'a b', games.GROUPS: '4×4', games.TARGET: '=20', games.ORDER: '1→4',
    games.MATH: '+−', games.SPRINT: '60', games.TRUTH: '✓×', games.MATCH: 'a=b', games.SPELL: 'abc'}
ABOUT = {games.WORD: '5 harfli yashirin so‘z, 6 ta urinish. Hammaga kuniga bitta, jon olmaydi.',
    games.FIND: 'Gapdagi bitta xato so‘zni topib bosing. 3 ta xato o‘yinni tugatadi.',
    games.BUILDING: 'Aralash so‘zlardan to‘g‘ri gap yig‘ing. 3 ta xato o‘yinni tugatadi.',
    games.GROUPS: 'Bir guruhga kiradigan 4 tasini toping. Hammasi bo‘lib 4 ta guruh.',
    games.TARGET: 'Berilgan sonlardan misol tuzing, kerakli javob chiqsin.',
    games.ORDER: 'Voqealarni eskisidan yangisiga tartiblang. 3 ta xato o‘yinni tugatadi.',
    games.MATH: 'Bir daqiqada nechta misol yechasiz? 3 ta xato o‘yinni tugatadi.',
    games.SPRINT: 'Bir daqiqada iloji boricha ko‘p savol yeching. 3 ta xato o‘yinni tugatadi.',
    games.TRUTH: 'Javob to‘g‘rimi? 45 soniyada tez qaror qiling. 3 ta xato o‘yinni tugatadi.',
    games.MATCH: 'So‘zni tarjimasi bilan juftlang. Birinchi urinishda topilgan juft hisobga o‘tadi.',
    games.SPELL: 'Aralashgan harflardan so‘zni yig‘ing.'}


def _uuid(value):
    try:
        return uuid.UUID(value or '')
    except ValueError:
        return None


@never_cache
@require_GET
def index(request):
    """Open to anybody; only playing asks for the short first launch."""
    player = current_player(request)
    boards = games.best_of_week()
    courses = list(play.subjects())
    asked = _uuid(request.GET.get('fan')) or (player and Round.objects.filter(player=player, kind__in=games.NAMES).order_by('-created_at')
        .values_list('course', flat=True).first())
    course = next((row for row in courses if row.pk == asked), courses[0] if courses else None)
    rows = [{'kind': kind, 'name': name, 'about': ABOUT[kind], 'sign': SIGN[kind],
        'mine': next((row for row in boards.get((kind, course.pk), []) if player and row['player'] == player.pk), None)}
        for kind, name in games.NAMES.items() if course and course in games.subjects(kind, courses)]
    stars = games.passed(player, course) if player and course else {}
    for row in rows:
        row['stars'] = sum(found for (kind, _), found in stars.items() if kind == row['kind'])
    data = {'tab': 'games', 'rows': rows, 'courses': courses, 'course': course, 'limit': games.XP_DAY, 'quests': quests.today(player) if player else None}
    return render(request, 'portal/games.html', context(player, **data) if player else {'student': None, **data})


@player_required
@require_GET
def levels(request, pk, kind):
    """The five levels of one game with their stars, and the open contest under them."""
    course = get_object_or_404(Course, pk=pk, is_active=True)
    if kind not in games.NAMES or kind == games.WORD or course not in games.subjects(kind):
        raise Http404
    stars = games.passed(request.player, course)
    top = games.top_level(request.player, course, kind, stars)
    names = dict(Question.GRADES)
    rows = [{'level': level, 'name': names[level], 'stars': range(stars.get((kind, level), 0)), 'empty': range(3 - stars.get((kind, level), 0)),
        'open': level <= top, 'next': level == top and (kind, level) not in stars} for level in games.LEVELS]
    board = games.board(request.player, kind, course)
    return render(request, 'portal/game_levels.html', context(request.player, tab='games', course=course, kind=kind, name=games.NAMES[kind],
        about=ABOUT[kind], sign=SIGN[kind], rows=rows, mine=board['mine'], got=sum(len(row['stars']) for row in rows)))


@player_required
@require_GET
def how(request, pk, kind):
    """How the game is played, with an example. The clock starts only after the button."""
    course = get_object_or_404(Course, pk=pk, is_active=True)
    if kind not in games.NAMES or course not in games.subjects(kind):
        raise Http404
    return render(request, 'portal/game_how.html', context(request.player, tab='games', course=course, kind=kind, name=games.NAMES[kind],
        sign=SIGN[kind], level=_level(request.GET), **howto.how(kind, course)))


def _level(data):
    return int(data['level']) if data.get('level') in ('1', '2', '3', '4', '5') else None


@player_required
@require_POST
def begin(request, pk, kind):
    if kind not in games.NAMES:
        raise Http404
    course, level, hearts = get_object_or_404(Course, pk=pk, is_active=True), _level(request.POST), play.hearts(request.player)
    fits = course in games.subjects(kind) and (not level or level <= games.top_level(request.player, course, kind)) and (not hearts or hearts['count'] or kind == games.WORD)
    if fits and 'ready' not in request.POST and not games.known(request.player, course, kind):
        return redirect(reverse('portal:game-how', args=[pk, kind]) + (f'?level={level}' if level else ''))
    try:
        row = games.start(request.player, course, kind, level)
    except ValidationError as exc:
        code = getattr(exc, 'code', '')
        return redirect('portal:game-levels', pk=pk, kind=kind) if code == 'level' else redirect('portal:premium' if code == 'lives' else 'portal:games')
    return redirect('portal:game', pk=row.pk)


@player_required
@require_GET
def game(request, pk):
    get_object_or_404(Round, pk=pk, player=request.player, kind__in=games.NAMES)
    row = games.finish(request.player, pk)
    if row.finished_at:
        request.player.refresh_from_db()  # the reward of the day fills the lives
        return render(request, 'portal/game_done.html', context(request.player, tab='games', row=row, name=games.NAMES[row.kind],
            level=row.grade and dict(Question.GRADES)[row.grade], stars=range(row.stars or 0), empty=range(3 - (row.stars or 0)),
            ahead=row.stars and row.grade < games.LEVELS[-1] and row.grade + 1, seconds=games.seconds(row), review=games.review(row), xp=play.total_xp(request.player), place=games.progress(request.player, row),
            quests=quests.today(request.player), full=not row.grade and row.right == games.MOST.get(row.kind) and not games.mistakes(row)))
    data = {'kind': row.kind, 'left': games.left(row), 'total': games.clock(row), 'mistakes': games.mistakes(row),
        'limit': games.limit(row), 'board': games.BOARD, **games.shown(row)}
    return render(request, 'portal/game.html', context(request.player, tab='games', row=row, name=games.NAMES[row.kind], data=data))


def rating_page(request, player, base):
    """Tab "O‘yinlar" of the rating: the best result of the week in one game and one subject."""
    kind = request.GET.get('kind')
    recent = Round.objects.filter(player=player, kind__in=games.NAMES).order_by('-created_at').values_list('kind', 'course').first()
    kind = kind if kind in games.NAMES else recent[0] if recent else games.MATH
    if not games.subjects(kind):
        kind = games.SPRINT
    courses = games.subjects(kind)
    asked = _uuid(request.GET.get('id')) or (recent[1] if recent and recent[0] == kind else None)
    course = next((row for row in courses if row.pk == asked), courses[0] if courses else None)
    return render(request, 'portal/game_rating.html', {**base, 'player': player, 'tab': 'rating', 'by': 'games', 'kind': kind, 'course': course,
        'kinds': [(key, name) for key, name in games.NAMES.items() if key == kind or games.subjects(key)], 'courses': courses,
        'rating': games.board(player, kind, course) if course else None})


@player_required
@require_POST
def answer(request, pk):
    get_object_or_404(Round, pk=pk, player=request.player, kind__in=games.NAMES)
    try:
        body = json.loads(request.body)
        if body.get('stop') is True:
            row = games.finish(request.player, pk, stop=True)
            return JsonResponse({'right': False, 'over': True, 'score': row.right})
        first, second = body['first'], body['second']
        if type(first) is not int:
            raise ValueError
        row, right, correct = games.answer(request.player, pk, first, second)
    except (ValueError, KeyError, TypeError, AttributeError, ValidationError):
        return JsonResponse({'error': 'Sahifani yangilang.'}, status=400)
    return JsonResponse({'right': right, 'over': row.finished_at is not None, 'score': row.right, 'correct': correct})
