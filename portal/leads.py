"""Staff side of open play (D53): who wants to study here, and which group suits which level."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from academics.lessons import tashkent_today
from academics.models import AuditEvent, Group
from accounts.policies import is_management, management_required
from . import enrol, invites
from .forms import GuideForm
from .models import GroupGuide, Invite, Player, Question, TrialRequest
from .questions import taught_courses

PAGE = 30


@management_required
@require_GET
def index(request):
    show = request.GET.get('show') if request.GET.get('show') in ('all', 'guests', 'invites') else 'open'
    trials = TrialRequest.objects.select_related('player__student', 'course', 'group')
    guests = Player.objects.filter(student__isnull=True)
    counts = {'open': trials.filter(status__in=['new', 'called']).count(), 'all': trials.count(), 'guests': guests.count(),
        'invites': invites.ready_count()}
    if show == 'guests':
        rows = guests.annotate(played=Count('rounds', filter=Q(rounds__finished_at__isnull=False))).order_by('-created_at')
    elif show == 'invites':
        rows = Invite.objects.select_related('friend', 'inviter', 'student').order_by(F('paid_at').desc(nulls_first=True), '-created_at')
    else:
        rows = trials if show == 'all' else trials.filter(status__in=['new', 'called']).order_by('-status', '-created_at')  # new first
    page = Paginator(rows, PAGE).get_page(request.GET.get('page'))
    if show == 'invites':
        page.object_list = invites.with_matches(page.object_list)
    else:
        page.object_list = list(page.object_list)
        enrol.with_matches(page.object_list if show == 'guests' else [row.player for row in page.object_list])
    return render(request, 'portal/leads.html', {'show': show, 'counts': counts, 'statuses': TrialRequest.STATUSES, 'page': page,
        'amount': invites.amount(), 'most': invites.MAX})


@management_required
@require_POST
def decide(request, pk):
    status = request.POST.get('status')
    if status not in dict(TrialRequest.STATUSES):
        raise PermissionDenied
    with transaction.atomic():
        row = get_object_or_404(TrialRequest.objects.select_for_update(of=('self',)).select_related('player'), pk=pk)
        if status == 'joined' and not row.player.student_id:
            # The pupil form is the only way to become a pupil; saving it sets this status.
            return redirect(f"{reverse('academics:create', args=['students'])}?player={row.player_id}")
        row.status, row.handled_by = status, request.user
        row.save(update_fields=['status', 'handled_by', 'updated_at'])
        AuditEvent.objects.create(actor=request.user, action='trial.status', entity='trial', entity_id=row.pk, changes={'status': status})
    messages.success(request, 'Holat saqlandi.')
    return redirect('portal:leads')


@management_required
@require_POST
def hide(request, pk):
    row = get_object_or_404(Player, pk=pk, student__isnull=True)
    row.hidden_at = None if row.hidden_at else timezone.now()
    row.save(update_fields=['hidden_at', 'updated_at'])
    messages.success(request, 'Ism reytingdan yashirildi.' if row.hidden_at else 'Ism yana reytingda ko‘rinadi.')
    return redirect(f"{reverse('portal:leads')}?show=guests")


def _groups(user):
    rows = Group.objects.filter(status='active').select_related('course', 'guide')
    if is_management(user):
        return rows
    today = tashkent_today()
    return rows.filter(course__in=taught_courses(user), assignments__in=user.teaching_assignments.filter(start_date__lte=today).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=today))).distinct()


@login_required
@require_http_methods(['GET', 'POST'])
def guides(request):
    """The teacher knows the level and the present topic of the group; newcomers get their advice from here."""
    rows = _groups(request.user).order_by('course__name', 'name')
    failed = None
    if request.method == 'POST':
        group = get_object_or_404(rows, pk=request.POST.get('group'))
        form = GuideForm(request.POST, instance=GroupGuide.objects.filter(pk=group.pk).first() or GroupGuide(group=group))
        if form.is_valid():
            guide = form.save(commit=False)
            guide.updated_by = request.user
            guide.save()
            messages.success(request, f'{group.name}: daraja saqlandi.')
            return redirect('portal:guides')
        failed = (group.pk, ' '.join(error for errors in form.errors.values() for error in errors))
    return render(request, 'portal/guides.html', {'rows': [{'group': group, 'guide': getattr(group, 'guide', None),
        'error': failed[1] if failed and failed[0] == group.pk else ''} for group in rows], 'grades': Question.GRADES,
        'management': is_management(request.user)}, status=400 if failed else 200)
