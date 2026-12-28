"""Pages of the battle of schools (D54): the Mini App side and the staff list."""
import uuid

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from academics.lessons import tashkent_today
from academics.models import AuditEvent
from accounts.policies import management_required
from . import battle
from .models import School
from .play_views import context, player_required

NAMED = 200


def _uuid(value):
    try:
        return uuid.UUID(value or '')
    except ValueError:
        return None


def invited_school(value):
    """The school in an invitation link, if it is real and visible."""
    pk = _uuid(value)
    return School.objects.filter(pk=pk, hidden_at__isnull=True).first() if pk else None


def _own(player):
    return player.school if player.school_id and not player.school.hidden_at else None


@player_required
@require_GET
def index(request):
    player = request.player
    school = _own(player)
    period = 'all' if request.GET.get('by') == 'all' else 'week'
    left = (battle.week()[1] - tashkent_today()).days
    champion = battle.table(period='last')['podium'][:1] if period == 'week' else []
    return render(request, 'portal/battle.html', context(player, tab='home', school=school, table=battle.table(school, period), left=left, period=period,
        champion=champion[0] if champion else None, heroes=battle.heroes(player, period) if school else [], minimum=battle.MIN_PLAYERS))


@player_required
@require_http_methods(['GET', 'POST'])
def choose(request):
    player, error = request.player, ''
    if request.method == 'POST':
        try:
            battle.choose(player, number=request.POST.get('number', ''), school_id=_uuid(request.POST.get('school')))
            return redirect('portal:battle')
        except ValidationError as exc:
            error = ' '.join(exc.messages)
    named = School.objects.filter(hidden_at__isnull=True).exclude(name__endswith='-maktab')[:NAMED]
    return render(request, 'portal/battle_choose.html', context(player, tab='home', school=_own(player), named=named, error=error,
        until=battle.locked_until(player), days=battle.LOCK.days), status=400 if error else 200)


@management_required
@require_http_methods(['GET', 'POST'])
def schools(request):
    """Lyceums and private schools have names; management adds them here, one per line."""
    if request.method == 'POST':
        lines = [battle.normal(line) for line in request.POST.get('names', '').splitlines() if line.strip()]
        if not lines or len(lines) > NAMED or any(len(name) > 80 for name, _ in lines):
            messages.error(request, 'Har qatorga bitta maktab yozing, nomi 80 belgidan oshmasin.')
            return redirect('portal:schools')
        with transaction.atomic():
            added = 0
            for name, key in lines:
                row, made = School.objects.get_or_create(key=key, defaults={'name': name})
                if made:
                    added += 1
                    AuditEvent.objects.create(actor=request.user, action='school.add', entity='school', entity_id=row.pk, changes={'name': name})
        messages.success(request, f'{added} ta maktab qo‘shildi.' if added else 'Bu maktablar ro‘yxatda bor.')
        return redirect('portal:schools')
    return render(request, 'portal/schools.html', {'rows': School.objects.annotate(count=Count('players')).order_by('-count', 'name')})


@management_required
@require_POST
def hide_school(request, pk):
    with transaction.atomic():
        row = get_object_or_404(School.objects.select_for_update(), pk=pk)
        row.hidden_at = None if row.hidden_at else timezone.now()
        row.save(update_fields=['hidden_at', 'updated_at'])
        AuditEvent.objects.create(actor=request.user, action='school.hide' if row.hidden_at else 'school.show', entity='school',
            entity_id=row.pk, changes={'name': row.name})
    messages.success(request, f'{row.name}: {"jangdan olindi" if row.hidden_at else "jangga qaytdi"}.')
    return redirect('portal:schools')
