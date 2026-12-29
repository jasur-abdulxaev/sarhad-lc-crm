import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from . import services
from .forms import LoginForm, ProfileForm, ResetForm, StaffForm, StateForm, UzPasswordChangeForm
from .models import ProfilePhoto, SecurityEvent, User
from .policies import is_management, management_required


logger = logging.getLogger(__name__)


def csrf_failure(request, reason=''):
    return render(request, 'csrf_failure.html', status=403)


@require_GET
def health_live(request):
    return JsonResponse({'status': 'ok'})


@require_GET
def health_ready(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except DatabaseError:
        logger.warning('database_readiness_unavailable')
        return JsonResponse({'status': 'unavailable'}, status=503, headers={'Cache-Control': 'no-store'})
    return JsonResponse({'status': 'ready'}, headers={'Cache-Control': 'no-store'})


@require_GET
def deployment_ready(request):
    database_response = health_ready(request)
    if database_response.status_code != 200:
        return database_response
    try:
        executor = MigrationExecutor(connection)
        pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
    except DatabaseError:
        logger.warning('database_readiness_unavailable')
        pending = True
    if pending:
        return JsonResponse({'status': 'unavailable'}, status=503, headers={'Cache-Control': 'no-store'})
    return database_response


@require_http_methods(['GET', 'POST'])
def sign_in(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    status = 200
    if request.method == 'POST' and form.is_valid():
        user, throttled = services.attempt_login(request, **form.cleaned_data)
        if user is not None:
            login(request, user)
            request.session['account_version'] = user.session_version
            if user.role == User.Role.SUPERADMIN and settings.OWNER_MFA_REQUIRED:
                request.session['owner_mfa'] = True
            return redirect('password-change' if user.must_change_password else 'dashboard')
        status = 429 if throttled else 200
        form.add_error(None, 'Kirish vaqtincha cheklangan. Keyinroq urinib ko‘ring.' if throttled else 'Login yoki parol noto‘g‘ri.')
    return render(request, 'accounts/login.html', {'form': form}, status=status)


@require_POST
def sign_out(request):
    logout(request)
    return redirect('login')


@login_required
@require_http_methods(['GET', 'POST'])
def change_password(request):
    form = UzPasswordChangeForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=request.user.pk)
            if not user.is_active or user.session_version != request.session.get('account_version'):
                raise PermissionDenied
            user.set_password(form.cleaned_data['new_password1'])
            user.must_change_password = False
            user.session_version += 1
            user.save(update_fields=['password', 'must_change_password', 'session_version'])
            SecurityEvent.objects.create(actor=user, target=user, action='password.changed')
        update_session_auth_hash(request, user)
        request.session['account_version'] = user.session_version
        return redirect('portal:teach' if request.session.get('app_teacher') else 'dashboard')
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Parolni almashtirish'})


@login_required
@require_http_methods(['GET', 'POST'])
def profile_edit(request):
    user = request.user
    form = ProfileForm(request.POST or None, request.FILES or None, initial={
        'first_name': user.first_name, 'last_name': user.last_name, 'phone': user.phone or ''})
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        image = None
        if data['photo']:
            try:
                image = services.square_photo(data['photo'])
            except ValidationError as exc:
                form.add_error('photo', exc)
        if form.is_valid():
            with transaction.atomic():
                locked = User.objects.select_for_update().get(pk=user.pk)
                locked.first_name, locked.last_name, locked.phone = data['first_name'], data['last_name'], data['phone']
                fields = ['first_name', 'last_name', 'phone']
                if image:
                    ProfilePhoto.objects.update_or_create(user=locked, defaults={'image': image})
                    locked.photo_version = (locked.photo_version or 0) + 1
                    locked.telegram_photo = None  # own choice: Telegram no longer replaces it (D67)
                    fields += ['photo_version', 'telegram_photo']
                elif data['remove_photo'] and locked.photo_version:
                    ProfilePhoto.objects.filter(user=locked).delete()
                    locked.photo_version = 0
                    fields.append('photo_version')
                locked.save(update_fields=fields)
                SecurityEvent.objects.create(actor=locked, target=locked, action='profile.updated')
            messages.success(request, 'Profil saqlandi.')
            return redirect('profile')
    return render(request, 'accounts/profile_edit.html', {'form': form, 'title': 'Profilni tahrirlash'})


@login_required
@require_GET
def profile_photo(request, user_id):
    # Staff-only app: any signed-in staff member may see colleagues' avatars, nothing else about them.
    photo = ProfilePhoto.objects.filter(user_id=user_id).values_list('image', flat=True).first()
    if photo is None:
        raise Http404
    response = HttpResponse(bytes(photo), content_type='image/jpeg')
    response['Cache-Control'] = 'private, max-age=31536000, immutable'
    return response


@login_required
@require_GET
def dashboard(request):
    # Explicit role projection: never serialize a User or a finance model for teachers.
    if request.user.role == User.Role.TEACHER:
        return profile(request)  # teacher home is the profile: groups, roster, today's lessons
    management = is_management(request.user)
    overview = None
    if management:
        from academics.lessons import tashkent_today
        from academics.models import LessonSession, SessionRoster
        today = tashkent_today()
        lessons = LessonSession.objects.exclude(status='cancelled')
        overview = {
            'has_lessons': lessons.exists(),
            'today': lessons.filter(local_date=today).count(),
            # Past 30 days only: older gaps are history, not today's work.
            'unmarked': lessons.filter(local_date__lt=today, local_date__gte=today - timedelta(days=30),
                                       roster__mark=SessionRoster.Mark.UNMARKED).distinct().count(),
        }
        overview.update(management_numbers(today))
    return render(request, 'accounts/dashboard.html', {
        'overview': overview,
        'management': management,
        'display_name': request.user.first_name or request.user.username,
        'role_label': request.user.get_role_display(),
    })


def management_numbers(today):
    """Owner request 2026-12-21: the management home shows the centre at a glance, like the teacher home."""
    from datetime import datetime, time

    from django.db.models import Count, Q, Sum
    from django.utils import timezone

    from academics.models import Group, LessonSession, SessionRoster, Student
    from billing.models import Payment
    from billing.selectors import debtors
    from portal import starter
    from portal.models import Feedback
    from portal.services import pending_orders

    tz = timezone.get_current_timezone()
    month_start = timezone.make_aware(datetime.combine(today.replace(day=1), time.min), tz)
    debt_rows = debtors()
    # A day without lessons shows the next lesson day instead of an empty card.
    day = today if LessonSession.objects.filter(local_date=today).exists() else (LessonSession.objects.filter(
        local_date__gt=today).exclude(status='cancelled').order_by('local_date').values_list('local_date', flat=True).first() or today)
    lessons = LessonSession.objects.filter(local_date=day).order_by('starts_at').annotate(
        pupils=Count('roster'), unmarked=Count('roster', filter=Q(roster__mark=SessionRoster.Mark.UNMARKED)),
    ).values('id', 'group_id', 'group__name', 'room__name', 'teacher__first_name', 'teacher__last_name',
             'teacher__username', 'starts_at', 'ends_at', 'status', 'pupils', 'unmarked')
    unread = Feedback.objects.filter(seen_at__isnull=True)
    orders = pending_orders()
    return {
        'app_empty': starter.needed(),
        'order': orders.select_related('redemption__entry__wallet__student').order_by('-redemption__created_at').first(),
        'order_count': orders.count(),
        'feedback': unread.select_related('student').first(),
        'feedback_count': unread.count(),
        'students': Student.objects.filter(status=Student.Status.ACTIVE).count(),
        'groups': Group.objects.filter(status=Group.Status.ACTIVE).count(),
        'collected': Payment.objects.filter(received_at__gte=month_start).aggregate(total=Sum('amount'))['total'] or 0,
        'debtors': len(debt_rows),
        'debt': sum(row['debt'] for row in debt_rows),
        'lessons': list(lessons),
        'lesson_day': day,
        'month': today,
    }


@login_required
@require_GET
def profile(request):
    context = {'profile': {
        'name': request.user.get_full_name() or request.user.username,
        'username': request.user.username, 'role': request.user.get_role_display(),
        'joined': request.user.date_joined, 'phone': request.user.phone,
    }}
    if is_management(request.user) and settings.TELEGRAM_BOT_TOKEN:
        from portal.models import StaffChat
        context['alerts'] = 'on' if StaffChat.objects.filter(pk=request.user.pk).exists() else 'off'
    if request.user.role == User.Role.TEACHER:
        # Teacher home: own groups and one selected group's roster; same projections as the journal.
        from academics import selectors
        groups = selectors.teacher_group_rows(request.user)
        for group in groups:
            group['info'] = selectors.teacher_group_info(request.user, group['id'])
        selected = next((g for g in groups if str(g['id']) == request.GET.get('group')), groups[0] if groups else None)
        from academics.lessons import tashkent_today, visible_sessions
        context['teacher_lessons'] = list(visible_sessions(request.user).filter(local_date=tashkent_today()).order_by(
            'starts_at').values('id', 'group_id', 'group__name', 'room__name', 'starts_at', 'ends_at', 'status'))
        detail = selectors.teacher_group_detail(request.user, selected['id']) if selected else None
        if detail:
            from billing.selectors import payment_marks
            marks = payment_marks(row['student_id'] for row in detail['students'])
            for row in detail['students']:
                row['pay'] = marks.get(str(row['student_id']))
        from reporting.teacher_pay import overview
        context.update(groups=groups, selected=selected, selected_detail=detail,
            pay=overview(request.user, tashkent_today().replace(day=1)) if groups else None)
    return render(request, 'accounts/profile.html', context)


def _staff_scope(actor):
    qs = User.objects.order_by('first_name', 'username')
    if actor.role == User.Role.ADMIN:
        qs = qs.filter(role=User.Role.TEACHER)
    return qs


@management_required
@require_GET
def settings_hub(request):
    return render(request, 'accounts/settings_hub.html')


@management_required
@require_GET
def staff_list(request):
    return render(request, 'accounts/staff.html', {'staff': _staff_scope(request.user)})


@management_required
@require_http_methods(['GET', 'POST'])
def staff_create(request):
    form = StaffForm(request.POST or None, actor=request.user)
    if request.method == 'POST' and form.is_valid():
        try:
            services.create_staff(actor=request.user, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        except IntegrityError:
            form.add_error('username', 'Bu login band.')
        else:
            messages.success(request, 'Hisob yaratildi. Vaqtinchalik parolni xavfsiz alohida kanal orqali bering.')
            return redirect('staff-list')
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Xodim yaratish'})


@management_required
@require_http_methods(['GET', 'POST'])
def staff_state(request, user_id):
    target = get_object_or_404(_staff_scope(request.user), pk=user_id)
    form = StateForm(request.POST or None, initial={'active': '1' if target.is_active else '0'})
    if request.method == 'POST' and form.is_valid():
        try:
            services.change_account_state(actor=request.user, target_id=target.pk, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect('staff-list')
    return render(request, 'accounts/form.html', {'form': form, 'title': f'Hisob holati: {target.username}'})


@management_required
@require_http_methods(['GET', 'POST'])
def staff_reset(request, user_id):
    target = get_object_or_404(_staff_scope(request.user), pk=user_id)
    form = ResetForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            services.reset_password(actor=request.user, target_id=target.pk, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect('staff-list')
    return render(request, 'accounts/form.html', {'form': form, 'title': f'Parolni tiklash: {target.username}'})
