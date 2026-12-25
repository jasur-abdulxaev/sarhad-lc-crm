"""Shared daily group workspace; all writes reuse locked attendance/coin services."""
import calendar
from datetime import date

from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError
from django.db.models import Q, Sum
from accounts.policies import is_management
from django.shortcuts import redirect
from django.urls import reverse
from gamification.forms import JOURNAL_DEDUCTION_REASON, JournalCoinForm as AwardForm
from gamification import selectors as coin_selectors, services as coin_services
from . import lessons, selectors
from .forms import attendance_field
from .models import WEEKDAYS, SessionRoster
from .services import Conflict
from .form_errors import add_form_errors

MONTHS = ('yan', 'fev', 'mar', 'apr', 'may', 'iyun', 'iyul', 'avg', 'sen', 'okt', 'noy', 'dek')


def workspace(request, group_id, management_group=None):
    management = management_group is not None
    if management and not is_management(request.user):
        raise PermissionDenied
    today = lessons.tashkent_today()
    month = today.replace(day=1)
    if request.GET.get('month'):
        try:
            month = date.fromisoformat(request.GET['month'] + '-01')
        except ValueError:
            pass
    month_query = f'?month={month:%Y-%m}' if 'month' in request.GET else ''
    if management:
        group = dict(id=management_group.pk, name=management_group.name,
            course__name=management_group.course.name)
        group['students'] = list(management_group.enrollments.filter(join_date__lte=today).filter(
            Q(leave_date__isnull=True) | Q(leave_date__gte=today)).order_by('student__full_name').values(
                'student_id', 'student__full_name', 'student__internal_code', 'student__status',
                'student__parent_contact', 'student__parent_contact_name'))
    else:
        group = selectors.teacher_group_detail(request.user, group_id)
    sessions = list(lessons.visible_sessions(request.user).filter(group_id=group_id,
        local_date=today).exclude(status='cancelled').values('id', 'version', 'starts_at', 'ends_at', 'room__name'))
    if not management and request.method == 'POST' and request.POST.get('action') == 'mark':
        class CellForm(forms.Form):
            lesson_id = forms.ChoiceField(choices=[(str(s['id']), str(s['id'])) for s in sessions])
            student_id = forms.UUIDField()
            expected_version = forms.IntegerField(min_value=1)
            mark = forms.ChoiceField(choices=(*SessionRoster.MARK_OPTIONS,
                (SessionRoster.Mark.UNMARKED, SessionRoster.Mark.UNMARKED.label)))
        cell = CellForm(request.POST)
        cell_status = 400
        if cell.is_valid():
            data = cell.cleaned_data
            try:
                lessons.mark_attendance(actor=request.user, session_id=data['lesson_id'],
                    expected_version=data['expected_version'], marks={str(data['student_id']): data['mark']},
                    allow_clear=True)
            except (ValidationError, IntegrityError, Conflict) as exc:
                cell_status = add_form_errors(cell, exc)
            else:
                return redirect(reverse('academics:teaching-group', args=[group_id]) + month_query)
        from django.http import JsonResponse
        return JsonResponse({'error': 'Davomat saqlanmadi. Sahifani yangilang va qayta urinib ko‘ring.',
                             'details': cell.errors}, status=cell_status)
    selected = request.POST.get('lesson_id') if request.method == 'POST' else request.GET.get('lesson')
    session = next((s for s in sessions if str(s['id']) == selected), None)
    if session is None and not selected and sessions:
        session = sessions[0]
    roster = list(SessionRoster.objects.filter(session_id=session['id']).values(
        'student_id', 'student__full_name', 'student__internal_code', 'mark')) if session else []
    fields = {'lesson_id': forms.ChoiceField(choices=[(str(s['id']), str(s['id'])) for s in sessions],
        widget=forms.HiddenInput, initial=session['id'] if session else None),
        'expected_version': forms.IntegerField(widget=forms.HiddenInput, initial=session['version'] if session else None)}
    if management:
        fields['reason'] = forms.CharField(label='Davomatni saqlash sababi', max_length=300,
            widget=forms.TextInput(attrs={'form': 'attendance-form'}))
    for row in roster:
        fields[str(row['student_id'])] = attendance_field(label=row['student__full_name'],
            mark=row['mark'], widget=forms.Select(attrs={'form': 'attendance-form'}))
    attendance_class = type('WorkspaceAttendanceForm', (forms.Form,), fields)
    action = request.POST.get('action') if request.method == 'POST' else None
    attendance = attendance_class(request.POST if action == 'attendance' else None)
    coin_enabled = not management or (management_group.status == 'active' and management_group.start_date <= today
        and (not management_group.end_date or management_group.end_date >= today))
    coins = {str(r['id']): r for r in coin_selectors.student_rows(request.user, group_id)} if coin_enabled else {}
    # Owner 2026-12-21: today's change is signed — awards add, deductions show as minus (e.g. −2).
    today_coins = {str(r['wallet_id']): r['total'] for r in coin_selectors.entries_for(request.user).filter(
        Q(actor=request.user, kind__in=['earn', 'deduction'])
        | Q(kind='reversal', reversal_of__actor=request.user, reversal_of__kind__in=['earn', 'deduction']),
        group_id=group_id, created_at__date=today).values('wallet_id').annotate(total=Sum('amount'))}
    award = AwardForm(request.POST if action == 'coin' else None)
    award.fields['student_id'].choices = [(key, row['full_name']) for key, row in coins.items()]
    status = 200
    active_form = attendance if action == 'attendance' else award
    if request.method == 'POST':
        if action not in ('attendance', 'coin'):
            status = 400
            attendance.add_error(None, 'Amalni tanlang.')
        elif active_form.is_valid():
            data = active_form.cleaned_data.copy()
            taken = -data['amount'] if action == 'coin' and data['amount'] < 0 else 0
            try:
                if action == 'attendance':
                    lesson_id, version = data.pop('lesson_id'), data.pop('expected_version')
                    lessons.mark_attendance(actor=request.user, session_id=lesson_id,
                        expected_version=version, reason=data.pop('reason', ''), marks=data)
                elif data['amount'] < 0:
                    category = data.pop('category_id')
                    data['amount'] = -data['amount']
                    coin_services.deduct(actor=request.user, group_id=group_id,
                        reason=category.name if category else JOURNAL_DEDUCTION_REASON, **data)
                else:
                    data['category_id'] = data['category_id'].pk if data['category_id'] else None
                    coin_services.award(actor=request.user, group_id=group_id, **data)
            except (ValidationError, IntegrityError, Conflict) as exc:
                status = add_form_errors(active_form, exc)
            else:
                messages.success(request, 'Davomat saqlandi.' if action == 'attendance'
                    else f'{taken} coin ayirildi.' if taken else 'Coin berildi.')
                url = reverse('academics:detail', args=['groups', group_id]) if management else reverse('academics:teaching-group', args=[group_id])
                query = ('?lesson=' + str(session['id']) if session else '') if management else month_query
                return redirect(url + query +
                    ('#student-' + data['student_id'] if action == 'coin' else '#today'))
        else:
            status = 400
    has_categories = award.fields['category_id'].queryset.exists()
    rows = []
    roster_ids = set()
    current = {str(r['student_id']): r for r in group['students']}
    # Snapshot roster remains visible even when enrollment was subsequently closed.
    for row in roster:
        key = str(row['student_id'])
        roster_ids.add(key)
        rows.append(dict(id=key, name=row['student__full_name'], contact=current.get(key),
            attendance=attendance[key], coin=coins.get(key)))
    for key, row in current.items():
        if key not in roster_ids:
            rows.append(dict(id=key, name=row['student__full_name'], contact=row, coin=coins.get(key)))
    for row in rows:
        row['today_coin'] = today_coins.get(row['id'], 0)
        if row['coin']:
            form = award if action == 'coin' and request.POST.get('student_id') == row['id'] else AwardForm(initial={'student_id': row['id']})
            form.fields['student_id'].widget = forms.HiddenInput()
            form.fields['student_id'].choices = [(key, value['full_name']) for key, value in coins.items()]
            # Unique field IDs keep labels unambiguous across inline forms.
            form.fields['category_id'].label = 'Sabab kategoriyasi'
            if not has_categories:
                form.fields['category_id'].widget = forms.HiddenInput()
            form.fields['amount'].widget.attrs.update(placeholder='+/−', title='5 yozsangiz qo‘shiladi, -3 yozsangiz ayiriladi')
            form.auto_id = 'coin_' + row['id'] + '_%s'
            row['award'] = form
    end = month.replace(day=calendar.monthrange(month.year, month.month)[1])
    month_lessons = list(lessons.visible_sessions(request.user).filter(group_id=group_id,
        local_date__range=(month, end)).exclude(status='cancelled').order_by('local_date', 'starts_at', 'pk').values(
            'id', 'local_date', 'starts_at', 'version')) if not management else []
    month_days = {}
    for lesson in month_lessons:
        day = lesson['local_date']
        month_days.setdefault(day, {'date': day, 'weekday': WEEKDAYS[day.weekday()], 'lessons': []})
        month_days[day]['lessons'].append(lesson)
    initial_day = None
    if month <= today <= end:
        initial_day = next((day for day in month_days if day >= today), None) or next(reversed(month_days), None)
    marks = {}
    known_students = {row['id'] for row in rows}
    for entry in SessionRoster.objects.filter(session_id__in=[lesson['id'] for lesson in month_lessons]).values(
            'student_id', 'student__full_name', 'session_id', 'mark'):
        student_id = str(entry['student_id'])
        marks[student_id, entry['session_id']] = entry['mark']
        if student_id not in known_students:
            # Keep historical attendance without exposing a former student's contact or wallet.
            rows.append(dict(id=student_id, name=entry['student__full_name'], today_coin=0))
            known_students.add(student_id)
    if not management:
        rows.sort(key=lambda row: (row['name'].casefold(), row['id']))
    from billing.selectors import payment_marks
    pay = payment_marks(row['id'] for row in rows)
    for row in rows:
        row['pay'] = pay.get(row['id'])
        row['cells'] = []
        for day in month_days.values():
            cells = []
            for lesson in day['lessons']:
                mark = SessionRoster.display_mark(marks.get((row['id'], lesson['id'])))
                cells.append(dict(lesson=lesson, mark=mark,
                    label=SessionRoster.Mark(mark).label if mark else '—',
                    editable=bool(mark and day['date'] == today)))
            row['cells'].append(dict(date=day['date'], lessons=cells))
    month_index = month.year * 12 + month.month - 1
    previous = date((month_index - 1) // 12, (month_index - 1) % 12 + 1, 1) if month_index > 12 else month
    following = date((month_index + 1) // 12, (month_index + 1) % 12 + 1, 1) if month_index < 119999 else month
    return dict(group=group, groups=selectors.teacher_group_rows(request.user), today=today,
        month=month, month_label=f'{MONTHS[month.month - 1]} {month.year}', month_query=month_query, previous_month=previous, next_month=following, month_lessons=month_lessons,
        month_days=month_days.values(), initial_day=initial_day,
        sessions=sessions, selected_session=session, attendance=attendance, rows=rows, status=status, management=management,
        coin_errors=' '.join(text for texts in award.errors.values() for text in texts) if action == 'coin' else None)
