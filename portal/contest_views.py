from datetime import timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from academics.lessons import tashkent_today
from academics.models import Course
from accounts.policies import management_required
from . import contests
from .forms import ContestForm
from .models import Contest, ContestEntry
from .rating import scopes
from .views import _context, student_required


@student_required
@require_http_methods(['GET', 'POST'])
def play(request, pk):
    student = request.student
    contest = get_object_or_404(Contest.objects.select_related('course'), pk=pk, cancelled_at__isnull=True,
        course__in=[course for course, _ in scopes(student, 'course')])
    error = ''
    if request.method == 'POST':
        try:
            if request.POST.get('action') == 'begin':
                contests.begin(student=student, contest=contest)
            else:
                contests.submit(student=student, contest=contest, answers={name[2:]: int(value)
                    for name, value in request.POST.items() if name.startswith('q-') and value in ('1', '2', '3', '4')})
        except ValidationError as exc:
            error = ' '.join(exc.messages)
        else:
            return redirect('portal:contest', pk=pk)
    today = tashkent_today()
    entry = ContestEntry.objects.filter(contest=contest, student=student).first()
    running = entry is not None and entry.finished_at is None and contests.seconds_left(entry) > 0
    over = contest.ends_on < today
    context = _context(student, tab='home', contest=contest, entry=entry, running=running, over=over, error=error,
        size=contests.SIZE, minutes=contests.MINUTES, needed=contests.NEEDED, waiting=contest.starts_on > today,
        expired=entry is not None and entry.finished_at is None and not running)
    if running:
        context.update(questions=contests.questions_of(contest), seconds=contests.seconds_left(entry))
    else:
        context['board'] = contests.board(contest, student)
        if over and entry:  # answers are shown only when nobody can still play
            context['review'] = [{'question': row, 'right': getattr(row, f'option_{row.answer}'),
                'correct': entry.answers.get(str(row.pk)) == row.answer} for row in contests.questions_of(contest)]
    return render(request, 'portal/contest.html', context, status=400 if error else 200)


@management_required
@require_http_methods(['GET', 'POST'])
def manage(request):
    today = tashkent_today()
    form = ContestForm(request.POST or None, initial={'starts_on': today, 'ends_on': today + timedelta(days=6 - today.weekday())})
    form.fields['course'].queryset = Course.objects.filter(is_active=True).annotate(
        ready=Count('questions', filter=Q(questions__status='approved'))).filter(ready__gte=contests.SIZE)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            contests.create(actor=request.user, course=data['course'], level=data['level'], starts_on=data['starts_on'],
                ends_on=data['ends_on'], prizes=(data['prize_1'], data['prize_2'], data['prize_3']))
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            messages.success(request, 'Kontest ochildi. Shu fandagi o‘quvchilarga ilovada ko‘rinadi.')
            return redirect('portal:contests')
    rows = Contest.objects.select_related('course').annotate(
        players=Count('entries', filter=Q(entries__finished_at__isnull=False)))[:30]
    listing = [{'contest': row, 'ready': contests.ready_to_award(row), 'state': 'Bekor qilingan' if row.cancelled_at
        else 'Yakunlangan' if row.awarded_at else 'Natija kutilmoqda' if row.ends_on < today
        else 'Boshlanmagan' if row.starts_on > today else 'Davom etmoqda',
        'leaders': [] if row.cancelled_at else list(contests.ranked(row)[:3])} for row in rows]
    return render(request, 'portal/contests.html', {'form': form, 'rows': listing, 'limit': contests.MONTHLY_PRIZES,
        'needed': contests.NEEDED, 'size': contests.SIZE, 'minutes': contests.MINUTES}, status=400 if form.errors else 200)


@management_required
@require_POST
def decide(request, pk, action):
    run = {'award': contests.award, 'cancel': contests.cancel}.get(action)
    if run is None:
        raise Http404
    get_object_or_404(Contest, pk=pk)
    try:
        run(actor=request.user, contest_id=pk)
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    else:
        messages.success(request, 'Natija tasdiqlandi, coinlar berildi.' if action == 'award' else 'Kontest bekor qilindi.')
    return redirect('portal:contests')
