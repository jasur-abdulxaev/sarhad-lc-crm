"""Mini App pages of the small games (D55)."""
import json
import uuid

from django.core.exceptions import ValidationError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from academics.models import Course
from . import games, play, quests
from .models import Round
from .play_views import context, current_player, player_required

ABOUT = {games.GROUPS: '16 ta so‘z ichida 4 ta guruh yashiringan. Bir-biriga mos to‘rttasini toping. 4 ta xato o‘yinni tugatadi.',
    games.TARGET: 'Hamma sonni ishlatib, nishondagi sonni hosil qiling. Osondan qiyinga 10 ta masala.',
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
    rows = []
    for kind, name in games.NAMES.items():
        subjects = [{'course': course, 'mine': next((row for row in boards.get((kind, course.pk), []) if player and row['player'] == player.pk), None)}
            for course in games.subjects(kind)]
        if subjects:
            rows.append({'kind': kind, 'name': name, 'about': ABOUT[kind], 'subjects': subjects})
    data = {'tab': 'games', 'rows': rows, 'limit': games.XP_DAY, 'quests': quests.today(player) if player else None}
    return render(request, 'portal/games.html', context(player, **data) if player else {'student': None, **data})


@player_required
@require_POST
def begin(request, pk, kind):
    if kind not in games.NAMES:
        raise Http404
    try:
        row = games.start(request.player, get_object_or_404(Course, pk=pk, is_active=True), kind)
    except ValidationError as exc:
        return redirect('portal:premium' if getattr(exc, 'code', '') == 'lives' else 'portal:games')
    return redirect('portal:game', pk=row.pk)


@player_required
@require_GET
def game(request, pk):
    get_object_or_404(Round, pk=pk, player=request.player, kind__in=games.NAMES)
    row = games.finish(request.player, pk)
    if row.finished_at:
        request.player.refresh_from_db()  # the reward of the day fills the lives
        return render(request, 'portal/game_done.html', context(request.player, tab='games', row=row, name=games.NAMES[row.kind],
            seconds=games.seconds(row), review=games.review(row), xp=play.total_xp(request.player), place=games.progress(request.player, row),
            quests=quests.today(request.player), full=row.right == games.MOST.get(row.kind) and not games.mistakes(row)))
    data = {'kind': row.kind, 'left': games.left(row), 'total': games.SECONDS[row.kind], 'mistakes': games.mistakes(row),
        'limit': games.LIMITS.get(row.kind, 0), 'board': games.BOARD, **games.shown(row)}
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
