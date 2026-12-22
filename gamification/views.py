from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from accounts.policies import is_management, management_required
from academics.models import Student
from academics.services import Conflict
from academics.form_errors import add_form_errors
from portal.models import RewardPhoto
from portal.services import pending_orders
from . import forms, selectors, services
from .models import CoinCategory, CoinEntry, Redemption, Reward


@login_required
@require_GET
def index(request):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from django.db.models import Count, Q, Sum

    from academics.lessons import tashkent_today
    from academics.models import Enrollment
    today = tashkent_today()
    start = datetime.combine(today.replace(day=1), datetime.min.time(), ZoneInfo('Asia/Tashkent'))
    groups = list(selectors.groups_for(request.user).order_by('name').values('id', 'name'))
    ids = [row['id'] for row in groups]
    pupils = dict(Enrollment.objects.filter(group_id__in=ids, join_date__lte=today, student__status='active').filter(
        Q(leave_date__isnull=True) | Q(leave_date__gte=today)).values('group_id').annotate(n=Count('student', distinct=True))
        .values_list('group_id', 'n'))
    month = CoinEntry.objects.filter(created_at__gte=start)
    earned = dict(month.filter(kind='earn', group_id__in=ids).values('group_id').annotate(n=Sum('amount'))
        .values_list('group_id', 'n'))
    for row in groups:
        row['pupils'], row['earned'] = pupils.get(row['id'], 0), earned.get(row['id'], 0)
    context = {'groups': groups, 'rewards': list(selectors.catalog_rows()), 'categories': list(selectors.category_rows()),
        'management': is_management(request.user), 'today': today}
    if context['management']:
        context['all_rewards'] = Reward.objects.order_by('-is_active', 'coin_price', 'name')
        context['all_categories'] = CoinCategory.objects.order_by('-is_active', 'name')
        totals = month.aggregate(earn=Sum('amount', filter=Q(kind='earn')), redeem=Sum('amount', filter=Q(kind='redeem')))
        context['month_earn'] = totals['earn'] or 0
        context['month_redeem'] = abs(totals['redeem'] or 0)
        context['pending_orders'] = pending_orders().count()
        context['in_stock'] = Reward.objects.filter(is_active=True, stock__gt=0).count()
        # Top recent awards are a review signal, never a hidden daily limit.
        context['largest'] = CoinEntry.objects.filter(kind='earn').order_by('-amount', '-created_at').values(
            'id', 'amount', 'created_at', 'actor__username', 'actor__first_name', 'actor__last_name',
            'wallet__student__full_name', 'group__name')[:10]
    return render(request, 'gamification/index.html', context)


@login_required
@require_http_methods(['GET', 'POST'])
def group(request, pk):
    group = get_object_or_404(selectors.groups_for(request.user).values('id', 'name'), pk=pk)
    rows = list(selectors.student_rows(request.user, pk))
    form = forms.AwardForm(request.POST if request.method == 'POST' else None)
    form.fields['student_id'].choices = [(str(row['id']), f"{row['full_name']} ({row['internal_code']})") for row in rows]
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['category_id'] = data['category_id'].pk if data['category_id'] else None
        try:
            services.award(actor=request.user, group_id=pk, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('coins:group', pk=pk)
    elif request.method == 'POST':
        status = 400
    return render(request, 'gamification/group.html', {'group': group, 'students': rows, 'form': form,
        'ranking': selectors.leaderboard(request.user, pk), 'management': is_management(request.user)}, status=status)


@login_required
@require_http_methods(['GET', 'POST'])
def deduct(request, group_id, student_id):
    student = get_object_or_404(selectors.student_rows(request.user, group_id), pk=student_id)
    back = (reverse('coins:group', args=[group_id]) if is_management(request.user)
            else reverse('academics:teaching-group', args=[group_id]) + '#student-' + str(student_id))
    form = forms.DeductForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST':
        status = 400
        if form.is_valid():
            try:
                entry = services.deduct(actor=request.user, group_id=group_id, student_id=student_id, **form.cleaned_data)
            except (ValidationError, IntegrityError, Conflict) as exc:
                status = add_form_errors(form, exc)
            else:
                messages.success(request, f"{student['full_name']} hamyonidan {-entry.amount} coin ayirildi.")
                return redirect(back)
    return render(request, 'academics/form.html', {'form': form, 'title': 'Coin ayirish',
        'intro': student['full_name'], 'hint': f"Hamyonda {student['coin_balance']} coin bor.",
        'submit_label': 'Coin ayirish', 'back': back}, status=status)


@login_required
@require_GET
def history(request):
    rows = selectors.entries_for(request.user).values('id', 'amount', 'kind', 'reason', 'category_name',
        'created_at', 'group__name', 'wallet__student__full_name', 'reversal_of__kind', 'reversal__id')
    return render(request, 'gamification/history.html', {'page': Paginator(rows, 25).get_page(request.GET.get('page')),
        'management': is_management(request.user)})


def _form(request, form, title, status=200, hint=''):
    return render(request, 'academics/form.html', {'form': form, 'title': title, 'hint': hint,
        'back': reverse('coins:index')}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def catalog_edit(request, kind, pk=None):
    model, form_class = (Reward, forms.RewardForm) if kind == 'rewards' else (CoinCategory, forms.CategoryForm)
    obj = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST if request.method == 'POST' else None, request.FILES or None, instance=obj,
        initial={'expected_version': obj.version if obj else None})
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        key, reason, expected = data.pop('key'), data.pop('reason'), data.pop('expected_version')
        photo = data.pop('photo', None)
        try:
            with transaction.atomic():
                saved = services.save_catalog(actor=request.user, model=model, data=data, key=key,
                    pk=pk, expected_version=expected, reason=reason)
                if photo:
                    RewardPhoto.objects.update_or_create(reward=saved, defaults={'image': photo})
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('coins:index')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Sovg‘a' if kind == 'rewards' else 'Coin sababi', status)


@management_required
@require_http_methods(['GET', 'POST'])
def redeem(request):
    form = forms.RedeemForm(request.POST if request.method == 'POST' else None)
    form.fields['student_id'].queryset = Student.objects.all()
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['student_id'], data['reward_id'] = data['student_id'].pk, data['reward_id'].pk
        try:
            services.redeem(actor=request.user, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('coins:redemptions')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, 'Sovg‘a topshirish', status, 'Sovg‘a haqiqatan topshirilganda saqlang. Coin va qoldiq birga kamayadi.')


@management_required
@require_GET
def redemptions(request):
    rows = Redemption.objects.select_related('entry__wallet__student', 'entry__reversal', 'order').order_by('-created_at')
    return render(request, 'gamification/redemptions.html', {'page': Paginator(rows, 25).get_page(request.GET.get('page')),
        'orders': pending_orders().select_related('redemption__entry__wallet__student').order_by('redemption__created_at')})


@management_required
@require_http_methods(['GET', 'POST'])
def correction(request, pk, action):
    if action == 'reverse':
        get_object_or_404(CoinEntry, pk=pk)
    elif action == 'cancel':
        get_object_or_404(Redemption, pk=pk)
    else:
        get_object_or_404(Student, pk=pk)
    form = (forms.AdjustForm if action == 'adjust' else forms.ReasonForm)(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            if action == 'reverse':
                services.reverse_award(actor=request.user, entry_id=pk, **form.cleaned_data)
            elif action == 'cancel':
                services.cancel_redemption(actor=request.user, redemption_id=pk, **form.cleaned_data)
            else:
                services.adjust(actor=request.user, student_id=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('coins:history')
    elif request.method == 'POST':
        status = 400
    return _form(request, form, {'reverse': 'Coin amalini qaytarish', 'cancel': 'Topshirishni bekor qilish', 'adjust': 'Coin tuzatishi'}[action], status,
        'Tarix o‘chirilmaydi. Sarflangan award reversalida tuzatish qarzi paydo bo‘lishi mumkin.')
