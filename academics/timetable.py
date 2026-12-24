"""The administrator's timetable: one day by room or one week by day (D64)."""
from collections import Counter
from datetime import date, datetime, time, timedelta
from urllib.parse import urlencode

from django import forms
from django.db.models import Count, Q
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone

from accounts.models import User

from .models import WEEKDAYS, Course, LessonSession, Room, SessionRoster

SHORT_DAYS = ('Du', 'Se', 'Cho', 'Pay', 'Ju', 'Sha', 'Yak')
PARITY = {'odd': (0, 2, 4), 'even': (1, 3, 5)}  # toq kunlar: Du, Cho, Ju; juft kunlar: Se, Pay, Sha
SHORTEST_SLOT = 30
TONES = 8  # colours of subjects in app.css
HOUR, QUIET_HOUR = 88, 26  # height of an hour in pixels; an early or late hour without lessons is folded


class TimetableFilter(forms.Form):
    date = forms.DateField(required=False, input_formats=['%Y-%m-%d'])
    room = forms.ModelChoiceField(Room.objects.all(), required=False)
    teacher = forms.ModelChoiceField(User.objects.filter(role='TEACHER'), required=False)


def _minutes(value):
    return value.hour * 60 + value.minute


def _clock(minutes):
    return f'{minutes // 60:02}:{minutes % 60:02}'


def _tones(rows):
    """One colour for each subject, by age, so a new subject never repaints the old ones; no repeats while colours last."""
    shown, taken, result = {row['group__course_id'] for row in rows}, set(), {}
    for index, pk in enumerate(Course.objects.order_by('created_at', 'pk').values_list('pk', flat=True)):
        if pk in shown:
            free = [(index + step) % TONES for step in range(TONES) if (index + step) % TONES not in taken]
            result[pk] = free[0] if free else index % TONES
            taken.add(result[pk])
    return result


def _rows(first, last):
    now = timezone.localtime()
    rows = list(LessonSession.objects.filter(local_date__range=(first, last)).order_by('starts_at', 'room__name', 'pk').annotate(
        unmarked=Count('roster', filter=Q(roster__mark=SessionRoster.Mark.UNMARKED)), pupils=Count('roster')).values(
        'id', 'local_date', 'starts_at', 'ends_at', 'status', 'room_id', 'room__name', 'teacher_id', 'teacher__first_name',
        'teacher__last_name', 'teacher__username', 'group_id', 'group__name', 'group__capacity', 'group__course_id', 'group__course__name',
        'unmarked', 'pupils'))
    for row in rows:
        row['teacher'] = f"{row['teacher__first_name']} {row['teacher__last_name']}".strip() or row['teacher__username']
        row['live'] = row['status'] != 'cancelled'
        begins, ends = (datetime.combine(row['local_date'], row[key], now.tzinfo) for key in ('starts_at', 'ends_at'))
        row['now'] = row['live'] and begins <= now < ends
        row['missing'] = row['live'] and row['unmarked'] and begins <= now
        row['begin'], row['end'] = _minutes(row['starts_at']), _minutes(row['ends_at'])
    tones = _tones(rows)
    for row in rows:
        row['tone'] = tones[row['group__course_id']]
    return rows


def _merge(rows, today):
    """Mon–Wed–Fri (or Tue–Thu–Sat) in one table: the same lesson of a group on several days is one card."""
    merged = {}
    for row in sorted(rows, key=lambda row: (not row['live'], row['local_date'])):
        lesson = (row['group_id'], row['room_id'], row['teacher_id'], row['begin'], row['end'])
        card = merged.get(lesson)
        if card is None:
            merged[lesson] = {**row, 'dates': [row['local_date']]}
        elif row['live'] == card['live']:
            card['dates'].append(row['local_date'])
            card['now'], card['missing'] = card['now'] or row['now'], card['missing'] or row['missing']
            card['pupils'] = max(card['pupils'], row['pupils'])
            if card['local_date'] < today:  # the card opens today's lesson or the next one
                card['id'], card['local_date'] = row['id'], row['local_date']
    for card in merged.values():
        card['days'] = '' if len(card['dates']) == 3 else ' · '.join(SHORT_DAYS[value.weekday()] for value in card['dates'])
    return list(merged.values())


class Scale:
    """Hours of the working day (08:00–20:00, longer when lessons need it) and the pixel where a minute stands."""

    def __init__(self, rows):
        busy = {hour for row in rows for hour in range(row['begin'] // 60, (row['end'] - 1) // 60 + 1)}
        self.hours, self.height = [], 0
        for hour in range(min(8, *busy, 8), max(19, *busy, 19) + 1):
            size = HOUR if hour in busy or 8 <= hour < 20 else QUIET_HOUR
            self.hours.append({'label': f'{hour:02}:00', 'start': hour * 60, 'top': self.height, 'size': size})
            self.height += size

    def at(self, minute):
        for hour in self.hours:
            if minute < hour['start'] + 60:
                return hour['top'] + max(minute - hour['start'], 0) * hour['size'] // 60
        return self.height

    def place(self, rows):
        """Cards of one column. Lessons that overlap (a cancelled one and its replacement) stand side by side."""
        cluster, until = [], 0
        for row in sorted(rows, key=lambda row: row['begin']):
            if row['begin'] >= until:
                cluster = []
            taken = {other['lane'] for other in cluster if other['end'] > row['begin']}
            row['lane'] = next(lane for lane in range(len(cluster) + 1) if lane not in taken)
            cluster.append(row)
            until = max(until if len(cluster) > 1 else 0, row['end'])
            for other in cluster:
                other['lanes'] = max(item['lane'] for item in cluster) + 1
            row['top'] = self.at(row['begin'])
            row['height'] = self.at(row['end']) - row['top']
        return rows

    def openings(self, rows, day, room_id, length, weekdays=()):
        """Links that open a new lesson in the free part of every hour, or a new group on several weekdays."""
        url = reverse('academics:create', args=['groups']) if weekdays else reverse('academics:lesson-create')
        now, result = timezone.localtime(), []
        live = sorted((row for row in rows if row['live']), key=lambda row: row['begin'])
        for hour in self.hours:
            begin, close = hour['start'], hour['start'] + 60
            for row in live:
                if row['begin'] <= begin < row['end']:
                    begin = row['end']
            following = min((row['begin'] for row in live if row['begin'] > begin), default=24 * 60 - 1)
            end = min(begin + length, following, 24 * 60 - 1)
            if (hour['size'] == QUIET_HOUR or close - begin < SHORTEST_SLOT or end - begin < SHORTEST_SLOT
                    or datetime.combine(day, time(begin // 60, begin % 60), now.tzinfo) < now):
                continue
            result.append({'top': self.at(begin), 'height': self.at(min(close, following)) - self.at(begin),
                'label': f'{_clock(begin)}–{_clock(end)}', 'url': url + '?' + urlencode(
                    {'date': day.isoformat(), 'room': room_id, 'starts_at': _clock(begin), 'ends_at': _clock(end), 'days': weekdays}, doseq=True)})
        return result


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
    lengths = Counter(row['end'] - row['begin'] for row in everything)
    length = lengths.most_common(1)[0][0] if lengths else 90
    days = [{'date': value, 'short': SHORT_DAYS[value.weekday()], 'name': WEEKDAYS[value.weekday()],
             'count': sum(row['live'] for row in rows if row['local_date'] == value),
             'missing': sum(bool(row['missing']) for row in rows if row['local_date'] == value)} for value in week]
    used = {row['room_id']: row['room__name'] for row in everything}
    active = list(Room.objects.filter(is_active=True).values_list('pk', 'name'))
    parity = PARITY.get(mode)
    first_free, weekdays = day, parity or ()
    if parity:
        picked = _merge([row for row in rows if row['local_date'].weekday() in parity], today)
        # A group opened from here starts on the first such day that is still ahead.
        first_free = next(value for value in (max(monday, today + timedelta(days=1)) + timedelta(days=step) for step in range(7))
                          if value.weekday() in parity)
    else:
        picked = [row for row in rows if mode == 'week' or row['local_date'] == day]
    now, scale = timezone.localtime(), None
    if mode != 'week':
        shown = {row['room_id'] for row in rows} if teacher else set(used)
        # Rooms with a lesson that day come first, so the day's lessons are in sight without scrolling sideways.
        busy_today = {row['room_id'] for row in picked}
        shown_day = today if parity and today in week and today.weekday() in parity else day
        columns = [{'name': name, 'date': shown_day, 'room_id': pk, 'lessons': [row for row in picked if row['room_id'] == pk]}
                   for pk, name in sorted(used.items(), key=lambda item: (item[0] not in busy_today, item[1])) if pk in shown]
    else:
        columns = [{**item, 'room_id': room.pk if room else None, 'lessons': [row for row in rows if row['local_date'] == item['date']]}
                   for item in days if rows]
    open_rooms = {pk for pk, _ in active} if not teacher and (not parity or week[-1] >= today) else set()
    if mode != 'week' or room or teacher:
        scale = Scale(picked)
        for column in columns:
            column['free'] = scale.openings(
                column['lessons'], first_free if parity else column['date'], column['room_id'], length, weekdays) if (
                column['room_id'] in open_rooms) else []
            scale.place(column['lessons'])
            if column['date'] == now.date() and (not parity or now.weekday() in parity) and scale.hours[0]['start'] <= _minutes(now) < scale.hours[-1]['start'] + 60:
                column['now'] = scale.at(_minutes(now))
        hours = scale.hours
    else:
        # The whole centre in a week has too many lessons at one time for a scale: they are listed under each other by hour.
        hours = [{'label': f'{hour:02}:00', 'cells': [[row for row in column['lessons'] if row['begin'] // 60 == hour] for column in columns]}
                 for hour in sorted({row['begin'] // 60 for row in rows})]
    step = timedelta(days=1 if mode == 'day' else 7)
    return render(request, 'academics/timetable.html', {
        'mode': mode, 'day': day, 'today': today, 'days': days, 'week_end': week[-1], 'week_start': week[0],
        'previous': day - step, 'next': day + step, 'is_current': (day == today if mode == 'day' else today in week),
        'tabs': [('day', 'Kun'), ('odd', 'Toq kunlar'), ('even', 'Juft kunlar'), ('week', 'Hafta')],
        'parity_days': ', '.join(WEEKDAYS[index] for index in parity) if parity else '',
        'columns': columns, 'hours': hours, 'scale': scale,
        'subjects': sorted({(row['group__course__name'], row['tone']) for row in picked if row['live']}),
        'total': sum(row['live'] for row in picked), 'missing': sum(bool(row['missing']) for row in picked),
        'cancelled': sum(not row['live'] for row in picked),
        'idle_rooms': [{'name': name, 'url': f"{reverse('academics:lesson-create')}?{urlencode({'date': day.isoformat(), 'room': pk})}"}
                       for pk, name in active if pk not in used] if mode == 'day' and not teacher and day >= today else [],
        'rooms': active, 'room': room, 'teacher': teacher,
        'teachers': User.objects.filter(role='TEACHER', is_active=True).order_by('first_name', 'username')})
