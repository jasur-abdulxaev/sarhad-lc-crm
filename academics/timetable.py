"""The administrator's timetable: one day by room or one week by day (D64)."""
from collections import Counter
from datetime import date, datetime, timedelta
from urllib.parse import urlencode

from django import forms
from django.db.models import Count, Q
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .models import WEEKDAYS, LessonSession, Room, SessionRoster

SHORT_DAYS = ('Du', 'Se', 'Cho', 'Pay', 'Ju', 'Sha', 'Yak')
SHORTEST_SLOT = 30


class TimetableFilter(forms.Form):
    date = forms.DateField(required=False, input_formats=['%Y-%m-%d'])
    room = forms.ModelChoiceField(Room.objects.all(), required=False)
    teacher = forms.ModelChoiceField(User.objects.filter(role='TEACHER'), required=False)


def _minutes(value):
    return value.hour * 60 + value.minute


def _clock(minutes):
    return f'{minutes // 60:02}:{minutes % 60:02}'


def _rows(first, last):
    now = timezone.localtime()
    rows = list(LessonSession.objects.filter(local_date__range=(first, last)).order_by('starts_at', 'room__name', 'pk').annotate(
        unmarked=Count('roster', filter=Q(roster__mark=SessionRoster.Mark.UNMARKED)), pupils=Count('roster')).values(
        'id', 'local_date', 'starts_at', 'ends_at', 'status', 'room_id', 'room__name', 'teacher_id', 'teacher__first_name',
        'teacher__last_name', 'teacher__username', 'group__name', 'group__capacity', 'group__course__name', 'unmarked', 'pupils'))
    for row in rows:
        row['teacher'] = f"{row['teacher__first_name']} {row['teacher__last_name']}".strip() or row['teacher__username']
        row['live'] = row['status'] != 'cancelled'
        begins, ends = (datetime.combine(row['local_date'], row[key], now.tzinfo) for key in ('starts_at', 'ends_at'))
        row['now'] = row['live'] and begins <= now < ends
        row['missing'] = row['live'] and row['unmarked'] and begins <= now
        filled = row['pupils'] / (row['group__capacity'] or 1)
        row['level'] = 'full' if filled >= 1 else 'half' if filled >= .5 else 'low'
    return rows


def _free(day, room_id, start, following, length):
    """Link that opens a new lesson in this gap, or nothing when the gap is over or too short."""
    now = timezone.localtime()
    begins, ends = _minutes(start), min([_minutes(start) + length, 24 * 60 - 1, *following])
    if ends - begins < SHORTEST_SLOT or datetime.combine(day, start, now.tzinfo) < now:
        return None
    return {'url': reverse('academics:lesson-create') + '?' + urlencode(
        {'date': day.isoformat(), 'room': room_id, 'starts_at': _clock(begins), 'ends_at': _clock(ends)}), 'until': _clock(ends)}


def _column(rows, slots, day, room_id, length, offer):
    """Cells of one room on one day; a long lesson covers every later start time it runs over (None = covered)."""
    cells, index = [None] * len(slots), 0
    while index < len(slots):
        inside, busy, end = [], None, index
        while end < len(slots) and (end == index or (busy and slots[end] < busy)):
            here = [row for row in rows if row['starts_at'] == slots[end]]
            inside += here
            busy = max([row['ends_at'] for row in here if row['live']] + ([busy] if busy else []), default=None)
            end += 1
        following = [_minutes(row['starts_at']) for row in rows if row['live'] and row['starts_at'] > slots[index]]
        cells[index] = {'lessons': inside, 'span': end - index,
                        'free': _free(day, room_id, slots[index], following, length) if offer and busy is None else None}
        index = end
    return cells


def timetable(request, today, mode):
    filters = TimetableFilter(request.GET)
    filters.is_valid()
    chosen, teacher, room = (filters.cleaned_data.get(key) for key in ('date', 'teacher', 'room'))
    # Keep a week of space on both ends, so the arrows never leave the calendar.
    day = min(max(chosen or today, date(2000, 1, 3)), date(2100, 1, 3))
    monday = day - timedelta(days=day.weekday())
    week = [monday + timedelta(days=offset) for offset in range(7)]
    room = room if mode == 'week' else None
    everything = _rows(week[0], week[-1])
    rows = [row for row in everything if (not teacher or row['teacher_id'] == teacher.pk) and (not room or row['room_id'] == room.pk)]
    slots = sorted({row['starts_at'] for row in (rows if teacher else everything)})
    lengths = Counter(_minutes(row['ends_at']) - _minutes(row['starts_at']) for row in everything)
    length = lengths.most_common(1)[0][0] if lengths else 90
    days = [{'date': value, 'short': SHORT_DAYS[value.weekday()], 'name': WEEKDAYS[value.weekday()],
             'count': sum(row['live'] for row in rows if row['local_date'] == value),
             'missing': sum(bool(row['missing']) for row in rows if row['local_date'] == value)} for value in week]
    used = {row['room_id']: row['room__name'] for row in everything}
    active = list(Room.objects.filter(is_active=True).values_list('pk', 'name'))
    if mode == 'day':
        shown = {row['room_id'] for row in rows} if teacher else set(used)
        # Rooms with a lesson that day come first, so the day's lessons are in sight without scrolling sideways.
        busy_today = {row['room_id'] for row in rows if row['local_date'] == day}
        columns = [{'pk': pk, 'name': name, 'today': False, 'cells': _column(
            [row for row in rows if row['room_id'] == pk and row['local_date'] == day], slots, day, pk, length,
            not teacher and pk in dict(active))} for pk, name in sorted(used.items(), key=lambda item: (item[0] not in busy_today, item[1])) if pk in shown]
    else:
        columns = []
        for item in days:
            if item['date'].weekday() == 6 and not any(row['local_date'] == item['date'] for row in rows):
                continue
            here = [row for row in rows if row['local_date'] == item['date']]
            if room:
                cells = _column(here, slots, item['date'], room.pk, length, not teacher and room.is_active)
            else:
                cells = [{'lessons': [row for row in here if row['starts_at'] == slot], 'span': 1, 'free': None} for slot in slots]
            columns.append({**item, 'today': item['date'] == today, 'cells': cells})
    step = timedelta(days=1 if mode == 'day' else 7)
    picked = [row for row in rows if mode == 'week' or row['local_date'] == day]
    return render(request, 'academics/timetable.html', {
        'mode': mode, 'day': day, 'today': today, 'days': days, 'week_end': week[-1], 'week_start': week[0],
        'previous': day - step, 'next': day + step, 'is_current': (day == today if mode == 'day' else today in week),
        'columns': columns, 'grid': [{'time': slot, 'cells': [column['cells'][index] for column in columns]}
                                     for index, slot in enumerate(slots)] if columns else [],
        'total': sum(row['live'] for row in picked), 'missing': sum(bool(row['missing']) for row in picked),
        'cancelled': sum(not row['live'] for row in picked),
        'idle_rooms': [{'name': name, 'url': f"{reverse('academics:lesson-create')}?{urlencode({'date': day.isoformat(), 'room': pk})}"}
                       for pk, name in active if pk not in used] if mode == 'day' and not teacher and day >= today else [],
        'rooms': active, 'room': room, 'teacher': teacher,
        'teachers': User.objects.filter(role='TEACHER', is_active=True).order_by('first_name', 'username')})
