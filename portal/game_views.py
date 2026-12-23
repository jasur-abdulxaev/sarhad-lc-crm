"""Mini App pages of the small games (D55)."""
import json

from django.core.exceptions import ValidationError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from academics.models import Course
from . import games, play
from .models import Question, Round
from .play_views import context, player_required

ABOUT = {games.SPRINT: 'Bir daqiqada iloji boricha ko‘p savol yeching. 3 ta xato qilsangiz, o‘yin tugaydi.',
    games.MATCH: 'So‘zni tarjimasi bilan juftlang. Birinchi urinishda topilgan har bir juft 1 XP.'}


@player_required
@require_GET
def index(request):
    rows = [{'kind': kind, 'name': name, 'about': ABOUT[kind], 'subjects': games.subjects(kind), 'record': games.record(request.player, kind)}
        for kind, name in games.NAMES.items()]
    return render(request, 'portal/games.html', context(request.player, tab='home', rows=rows, limit=games.XP_DAY))


@player_required
@require_POST
def begin(request, pk, kind):
    if kind not in games.NAMES:
        raise Http404
    try:
        row = games.start(request.player, get_object_or_404(Course, pk=pk, is_active=True), kind)
    except ValidationError:
        return redirect('portal:games')
    return redirect('portal:game', pk=row.pk)


@player_required
@require_GET
def game(request, pk):
    get_object_or_404(Round, pk=pk, player=request.player, kind__in=games.NAMES)
    row = games.finish(request.player, pk)
    if row.finished_at:
        return render(request, 'portal/game_done.html', context(request.player, tab='home', row=row, name=games.NAMES[row.kind],
            seconds=games.seconds(row), review=games.review(row), xp=play.total_xp(request.player),
            record=games.record(request.player, row.kind, row.course), full=row.kind == games.MATCH and row.right == games.WORDS))
    data = {'kind': row.kind, 'left': games.left(row), 'total': games.SECONDS[row.kind], 'right': row.right,
        'mistakes': games.mistakes(row), 'limit': games.MISTAKES if row.kind == games.SPRINT else 0, 'board': games.BOARD}
    # The answers stay on the server: the page only gets what the player may see.
    if row.kind == games.SPRINT:
        found = {str(item.pk): item for item in Question.objects.filter(pk__in=row.questions)}
        data.update(position=len(row.answers), questions=[{'text': found[pk].text, 'options': [text for _, _, text in found[pk].options]}
            for pk in row.questions])
    else:
        data.update(words=row.questions, done=[item[:2] for item in row.answers if item[2]])
    return render(request, 'portal/game.html', context(request.player, tab='home', row=row, name=games.NAMES[row.kind], data=data))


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
        if type(first) is not int or type(second) is not int:
            raise ValueError
        row, right = games.answer(request.player, pk, first, second)
    except (ValueError, KeyError, TypeError, AttributeError, ValidationError):
        return JsonResponse({'error': 'Sahifani yangilang.'}, status=400)
    return JsonResponse({'right': right, 'over': row.finished_at is not None, 'score': row.right})
