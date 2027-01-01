from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from accounts.policies import is_management, management_required
from . import lessons
from .forms import attendance_field, check_hours, time_widget
from .models import WEEKDAYS, Group, LessonSchedule, LessonSession, Room, SessionRoster
from .form_errors import add_form_errors
from .services import Conflict
from .timetable import timetable


class LessonForm(forms.Form):
    group_id = forms.ModelChoiceField(label='Guruh', queryset=Group.objects.filter(status='active'))
    room_id = forms.ModelChoiceField(label='Xona', queryset=Room.objects.filter(is_active=True))
    local_date = forms.DateField(label='Dars sanasi', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    starts_at = forms.TimeField(label='Boshlanish', widget=time_widget())
    ends_at = forms.TimeField(label='Tugash', widget=time_widget())
    makeup_for = forms.ModelChoiceField(label='O‘rniga o‘tiladigan bekor dars (ixtiyoriy)', required=False,
        queryset=LessonSession.objects.filter(status='cancelled'), label_suffix='')

    def clean(self):
        data = super().clean()
        check_hours(self, data)
        return data


class SlotForm(forms.Form):
    """The free slot picked in the timetable (D64); a wrong value is simply left empty."""
    date = forms.DateField(required=False, input_formats=['%Y-%m-%d'])
    room = forms.ModelChoiceField(Room.objects.filter(is_active=True), required=False)
    starts_at = forms.TimeField(required=False)
    ends_at = forms.TimeField(required=False)
    days = forms.TypedMultipleChoiceField(choices=tuple(enumerate(WEEKDAYS)), coerce=int, required=False)


def slot_initial(request):
    form = SlotForm(request.GET)
    form.is_valid()
    return {key: value for key, value in form.cleaned_data.items() if value is not None}


class LessonListFilter(forms.Form):
    date = forms.DateField(required=False, input_formats=['%Y-%m-%d'],
                           error_messages={'invalid': 'Sanani YYYY-MM-DD shaklida kiriting.'})
    room = forms.UUIDField(required=False, error_messages={'invalid': 'Xonani ro‘yxatdan tanlang.'})
    group = forms.UUIDField(required=False)


class ScheduleForm(LessonForm):
    local_date = None
    makeup_for = None
    weekdays = forms.TypedMultipleChoiceField(label='Dars bo‘ladigan hafta kunlari', coerce=int,
        choices=tuple(enumerate(WEEKDAYS)),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'weekday-options'}),
        help_text='Bir yoki bir nechta kunni tanlang. Tanlangan kunlarda xona va dars vaqti bir xil bo‘ladi.')
    start_date = forms.DateField(label='Jadval boshlanadigan sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        help_text='Darslar shu sanadan boshlab tanlangan hafta kunlarida yaratiladi.')
    end_date = forms.DateField(label='Jadval amal qiladigan oxirgi sana', widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        help_text='Bu sana ham kiradi. Shu kungacha darslar yaratiladi; guruh yopilmaydi. Oraliq ko‘pi bilan 366 kun.')
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)
    reason = forms.CharField(label='Izoh', max_length=300, required=False)


class ScheduleReplacementForm(ScheduleForm):
    weekdays = None
    weekday = forms.TypedChoiceField(label='Almashtiriladigan hafta kuni', coerce=int,
        choices=ScheduleForm.base_fields['weekdays'].choices)
    reason = forms.CharField(label='Almashtirish sababi', max_length=300)


@management_required
@require_http_methods(['GET', 'POST'])
def schedule_edit(request, pk=None):
    old = get_object_or_404(LessonSchedule, pk=pk) if pk else None
    form_class = ScheduleReplacementForm if old else ScheduleForm
    initial = {key: getattr(old, key) for key in form_class.base_fields if hasattr(old, key)} if old else {}
    if old:
        initial['expected_version'] = old.version
    elif request.method == 'GET' and request.GET.get('group'):
        group_filter = LessonListFilter({'group': request.GET['group']})
        if group_filter.is_valid():
            group_id = group_filter.cleaned_data['group']
            initial['group_id'] = group_id
            initial['weekdays'] = Group.objects.filter(pk=group_id, status=Group.Status.ACTIVE).values_list(
                'planned_weekdays', flat=True).first()
    posted = request.POST.copy() if request.method == 'POST' else None
    if posted is not None and not old and 'weekdays' not in posted and 'weekday' in posted:
        posted.setlist('weekdays', posted.getlist('weekday'))
    form = form_class(posted, initial=initial)
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['group_id'], data['room_id'] = data['group_id'].pk, data['room_id'].pk
        try:
            if old:
                data['weekdays'] = [data.pop('weekday')]
            lessons.create_schedules(actor=request.user, replace_id=pk, **data)
        except (ValidationError, IntegrityError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('academics:lessons')
    elif request.method == 'POST':
        status = 400
    return render(request, 'academics/form.html', {'form': form, 'title': 'Haftalik jadval',
        'hint': ('Faqat ushbu hafta kuni jadvali almashtiriladi. Boshqa kunlar o‘zgarmaydi; tarix saqlanadi.' if old else
                 'Haftada 3 kun bo‘lsa, uchalasini belgilang. Barcha kunlar birgalikda saqlanadi.'),
        'form_class': 'schedule-form',
        'back': reverse('academics:lessons')}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def lesson_cancel(request, pk):
    session = get_object_or_404(LessonSession, pk=pk)
    from .forms import ArchiveForm
    form = ArchiveForm(request.POST if request.method == 'POST' else None, initial={'expected_version': session.version})
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            lessons.cancel_session(actor=request.user, session_id=pk, **form.cleaned_data)
        except (ValidationError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect(f"{reverse('academics:lessons')}?view=day&date={session.local_date}")
    elif request.method == 'POST':
        status = 400
    return render(request, 'academics/form.html', {'form': form, 'title': 'Darsni bekor qilish',
        'back': reverse('academics:lessons')}, status=status)


@login_required
@require_GET
def lesson_list(request):
    today = lessons.tashkent_today()
    view = request.GET.get('view')
    if is_management(request.user) and (view in ('day', 'odd', 'even', 'week') or not request.GET):
        return timetable(request, today, view or 'day')
    sessions = lessons.visible_sessions(request.user)
    filters = LessonListFilter(request.GET)
    valid = filters.is_valid()
    group_id = filters.cleaned_data.get('group')
    if group_id:
        sessions = sessions.filter(group_id=group_id)
    rooms = sessions.order_by('room__name', 'room_id').values('room_id', 'room__name').distinct()
    selected_date = filters.cleaned_data.get('date')
    if not selected_date and request.GET.get('day') == 'today':
        selected_date = today
    room_id = filters.cleaned_data.get('room')
    if not valid:
        sessions = sessions.none()
    # Without a date the list starts at today; past lessons are a separate, newest-first view.
    when = 'past' if request.GET.get('when') == 'past' and not selected_date else 'upcoming'
    sessions = sessions.order_by('local_date', 'starts_at', 'pk')  # explicit: Meta ordering is dropped by Count()
    if selected_date:
        sessions = sessions.filter(local_date=selected_date)
    elif when == 'past':
        sessions = sessions.filter(local_date__lt=today).order_by('-local_date', '-starts_at', '-pk')
    else:
        sessions = sessions.filter(local_date__gte=today)
    if room_id:
        sessions = sessions.filter(room_id=room_id)
    rows = sessions.annotate(unmarked=Count('roster', filter=Q(roster__mark=SessionRoster.Mark.UNMARKED)),
        pupils=Count('roster')).values(
        'id', 'group__name', 'room__name', 'local_date', 'starts_at', 'ends_at', 'status', 'schedule_id', 'unmarked',
        'pupils', 'teacher__first_name', 'teacher__last_name', 'teacher__username',
    )
    return render(request, 'academics/lessons.html', {'page': Paginator(rows, 25).get_page(request.GET.get('page')),
        'today': today, 'selected_date': selected_date, 'when': when, 'group_filter': group_id or '',
        'rooms': rooms, 'room_filter': room_id, 'filter_errors': filters.errors})


@management_required
@require_http_methods(['GET', 'POST'])
def lesson_create(request):
    slot = slot_initial(request)
    form = LessonForm(request.POST if request.method == 'POST' else None, initial={'group_id': request.GET.get('group'),
        'local_date': slot['date'].isoformat() if slot.get('date') else None, 'room_id': slot.get('room'), 'starts_at': slot.get('starts_at'), 'ends_at': slot.get('ends_at')})
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        data['group_id'], data['room_id'] = data['group_id'].pk, data['room_id'].pk
        data['makeup_for'] = data['makeup_for'].pk if data['makeup_for'] else None
        try:
            session = lessons.create_session(actor=request.user, **data)
        except (ValidationError, IntegrityError) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('academics:lesson-detail', pk=session.pk)
    elif request.method == 'POST':
        status = 400
    new_group = {'extra_action_url': f"{reverse('academics:create', args=['groups'])}?{request.GET.urlencode()}",
                 'extra_action_label': 'Shu vaqtga yangi guruh ochish',
                 'extra_action_hint': 'Bitta dars uchun pastda guruhni tanlang. Har hafta takrorlansa, yangi guruh oching.'} if slot.get('starts_at') else {}
    return render(request, 'academics/form.html', {**new_group, 'form': form, 'title': 'Dars yaratish',
        'back': reverse('academics:lessons')}, status=status)


@login_required
@require_http_methods(['GET', 'POST'])
def lesson_detail(request, pk):
    session = get_object_or_404(lessons.visible_sessions(request.user).values(
        'id', 'group__name', 'room__name', 'local_date', 'starts_at', 'ends_at', 'status', 'version', 'schedule_id'), pk=pk)
    rows = list(SessionRoster.objects.filter(session_id=pk).order_by('student__full_name').values(
        'student_id', 'student__full_name', 'student__internal_code', 'mark'))
    fields = {'expected_version': forms.IntegerField(widget=forms.HiddenInput, initial=session['version']),
              'reason': forms.CharField(label='Tuzatish sababi', max_length=300, required=request.user.role != 'TEACHER')}
    for row in rows:
        fields[str(row['student_id'])] = attendance_field(label=row['student__full_name'], mark=row['mark'])
    form_class = type('AttendanceForm', (forms.Form,), fields)
    form = form_class(request.POST if request.method == 'POST' else None)
    read_only = session['status'] == 'cancelled' or session['local_date'] > lessons.tashkent_today() or (
        request.user.role == 'TEACHER' and session['local_date'] != lessons.tashkent_today())
    if read_only and request.method == 'GET':
        for field in form.fields.values():
            field.disabled = True
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        expected, reason = data.pop('expected_version'), data.pop('reason')
        try:
            lessons.mark_attendance(actor=request.user, session_id=pk, expected_version=expected, marks=data, reason=reason)
        except (ValidationError, Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('academics:lesson-detail', pk=pk)
    elif request.method == 'POST':
        status = 400
    links, back = [], reverse('academics:lessons')
    if is_management(request.user):
        back += f"?view=day&date={session['local_date']}"
        if session['status'] == 'scheduled':
            links.append((reverse('academics:lesson-cancel', args=[pk]), 'Darsni bekor qilish'))
        if session['schedule_id']:
            links.append((reverse('academics:schedule-replace', args=[session['schedule_id']]), 'Jadvalni almashtirish'))
    return render(request, 'academics/form.html', {'form': form, 'links': links,
        'title': f"{session['group__name']} · {session['local_date']:%d.%m.%Y}",
        'hint': f"{session['room__name']} · {session['starts_at']:%H:%M}–{session['ends_at']:%H:%M} · "
                f"{dict(LessonSession._meta.get_field('status').choices)[session['status']]}",
        'back': back, 'read_only': read_only,
        'guidance_title': 'Davomatni belgilash',
        'guidance_text': 'O‘qituvchi davomatni faqat darsning o‘z sanasida, Toshkent vaqti bo‘yicha saqlaydi. Boshqa sanadagi dars faqat ko‘rish uchun ochiladi. Coin berish dars kuniga bog‘liq emas.'}, status=status)
