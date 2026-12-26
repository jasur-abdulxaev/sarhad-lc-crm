"""The centre's present pupils, entered from one Excel list (D68).

The check really enters the list and takes it back, so what the administrator sees is exactly what will be saved.
Nothing is saved while any row has a mistake.
"""
import csv
import io
import re
from datetime import datetime, timedelta
from difflib import get_close_matches
from uuid import uuid4

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Min
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from academics.contacts import uzbek_phone
from academics.models import Enrollment, Group, LessonSchedule, LessonSession, Student
from academics.services import Conflict, _actor, add_enrollment, save_record
from accounts.policies import management_required
from . import invoicing, services

COLUMNS = ('Ism familiya', 'Guruh', 'Ota-ona ismi', 'Ota-ona raqami', 'Oylik narx', 'Qachongacha to‘lagan')
LIMIT = 50  # one request: every pupil also joins a year of lessons


class _TakeBack(Exception):
    pass


def _plain(text):
    """For comparing names: Excel and phones write the same apostrophe in five ways."""
    return ' '.join(re.sub('[‘’ʻʼ`´]', "'", text).split()).casefold()


def _person(name, phone):
    return _plain(name), re.sub(r'\D', '', phone)[-9:]


def _price(text):
    number = re.sub(r"\s*so.?m\.?$", '', text.strip(), flags=re.I)
    number = re.sub(r'[.,]00?$', '', number)
    if not re.fullmatch(r'\d+|\d{1,3}([ \u00a0\u202f.,]\d{3})+', number):
        raise ValidationError('Oylik narxni raqam bilan yozing. Masalan: 600000.')
    price = int(re.sub(r'\D', '', number))
    if 0 < price < 10_000 or price > services.MAX_MONEY:
        raise ValidationError('Oylik narx to‘liq so‘mda bo‘lsin. Masalan: 600000.')
    return price


def _day(text, today):
    for form in ('%d.%m.%Y', '%Y-%m-%d'):
        try:
            day = datetime.strptime(text, form).date()
        except ValueError:
            continue
        if not today - timedelta(days=366) <= day <= today + timedelta(days=366):
            raise ValidationError('To‘lagan sanani tekshiring: u bir yildan uzoq.')
        return day
    raise ValidationError('Sanani kun.oy.yil qilib yozing. Masalan: 19.01.2027.')


def read(text, today):
    """Rows as they were pasted from Excel. Every row keeps its own mistake."""
    lines = csv.reader(io.StringIO(text), delimiter='\t' if '\t' in text else ';')
    rows = []
    for line, cells in enumerate(lines, 1):
        cells = [' '.join(cell.split()) for cell in cells]
        if not any(cells) or (not rows and len(cells) > 1 and _plain(cells[1]) == 'guruh'):
            continue
        cells += [''] * (len(COLUMNS) - len(cells))
        name, group, parent, phone, price, paid = cells[:len(COLUMNS)]
        row = {'line': line, 'name': name, 'group': group, 'parent': parent, 'phone': uzbek_phone(phone)[0], 'state': 'new'}
        try:
            for value, column in zip(cells, COLUMNS[:4]):
                if not value:
                    raise ValidationError(f'«{column}» yozilmagan.')
            if any(cells[len(COLUMNS):]):
                raise ValidationError(f'Ustunlar {len(COLUMNS)} tadan ko‘p.')
            row['price'] = _price(price) if price else None
            row['paid'] = _day(paid, today) if paid else None
        except ValidationError as exc:
            row.update(state='error', error=' '.join(exc.messages))
        rows.append(row)
    return rows


def _group(name, groups):
    if _plain(name) in groups:
        return groups[_plain(name)]
    near = get_close_matches(_plain(name), groups, n=1)
    raise ValidationError(f'«{name}» guruhi saytda yo‘q.' + (f' Balki «{groups[near[0]].name}»?' if near else ' Avval guruhni oching.'))


def _lessons_before_the_timetable(group, month):
    """The month's lessons held before the group's timetable was entered on the website. They count in the month's price."""
    first = LessonSession.objects.filter(group=group).aggregate(day=Min('local_date'))['day']
    days = [month + timedelta(days=number) for number in range((first - month).days)] if first else []
    weekdays = list(LessonSchedule.objects.filter(group=group, is_active=True).values_list('weekday', flat=True))
    return sum(weekdays.count(day.weekday()) for day in days)


def _first_bill(actor, row, enrollment):
    """Days already paid cost nothing; the first bill covers the rest of that month, then every month is a full one."""
    paid, joined = row['paid'], enrollment.join_date
    if paid and paid >= joined:
        services.freeze_enrollment(actor=actor, enrollment_id=enrollment.pk, start_date=joined, end_date=paid,
            reason='Ro‘yxatdan kiritildi: bu kunlar oldin to‘langan', key=uuid4())
    elif paid and paid < joined - timedelta(days=1):
        row['note'] = 'To‘lagan muddati o‘tgan. Hisob bugundan boshlanadi, oldingi kunlar qarzi kiritilmaydi.'
    due = max(joined, paid + timedelta(days=1)) if paid else joined
    month = due.replace(day=1)
    bill = invoicing.preview(actor=actor, enrollment_id=enrollment.pk, month=month)
    if not bill['eligible_lessons']:  # paid until the month's last lesson
        due = month = (month + timedelta(days=31)).replace(day=1)
        bill = invoicing.preview(actor=actor, enrollment_id=enrollment.pk, month=month)
    earlier = _lessons_before_the_timetable(enrollment.group, month)
    if earlier and bill['monthly_price']:
        lessons = bill['total_lessons']
        services.create_terms(actor=actor, enrollment_id=enrollment.pk, start_month=month, end_month=month,
            monthly_price=round(bill['monthly_price'] * lessons / (lessons + earlier)), discount_kind='none', discount_value=0,
            reason=f'Ro‘yxatdan kiritildi: oyning {earlier} ta darsi jadval saytga kiritilishidan oldin o‘tgan', key=uuid4())
        bill = invoicing.preview(actor=actor, enrollment_id=enrollment.pk, month=month)
    row.update(due=due, amount=bill['net'], lessons=bill['eligible_lessons'], of=bill['total_lessons'] + earlier)
    if bill['net']:
        invoicing.issue_invoice(actor=actor, enrollment_id=enrollment.pk, month=month, due_date=due,
            fingerprint=bill['fingerprint'], key=uuid4())


def _enter(actor, row, groups, people, today):
    group = _group(row['group'], groups)
    row['group'] = group.name
    student = people.get(_person(row['name'], row['phone']))
    if student and Enrollment.objects.filter(student=student, group=group).exclude(leave_date__lt=today).exists():
        row['state'] = 'there'
        return
    if student is None:
        student = save_record(actor=actor, model=Student, data={'full_name': row['name'],
            'parent_contact_name': row['parent'], 'parent_contact': row['phone']})
    else:
        row['state'] = 'join'
    price = group.monthly_price if row['price'] is None else row['price']
    if row['price'] is None and not price:
        raise ValidationError('Guruhning narxi saytda 0. Oylik narxni yozing (bepul bo‘lsa, 0).')
    enrollment = add_enrollment(actor=actor, group_id=group.pk, student=student, join_date=max(today, group.start_date),
        price_override=None if price == group.monthly_price else price)
    row['price'] = price
    _first_bill(actor, row, enrollment)
    people[_person(row['name'], row['phone'])] = student


def enter(*, actor, text, shown=None):
    """(rows, mark, saved). Saves only the very list the administrator was shown, and only when it has no mistakes."""
    today = timezone.localdate()
    rows = read(text, today)
    if not rows or len(rows) > LIMIT:
        raise ValidationError(f'Bir martada ko‘pi bilan {LIMIT} o‘quvchi kiritiladi, sizda {len(rows)} ta. Ro‘yxatni bo‘lib kiriting.'
            if rows else 'Ro‘yxat bo‘sh. Excel’dan o‘quvchilarni nusxalab, shu yerga qo‘ying.')
    try:
        with transaction.atomic():
            actor = _actor(actor)
            groups = {_plain(group.name): group for group in Group.objects.filter(status__in=['draft', 'active'])}
            # An active pupil wins over one who left with the same name and number.
            people = {_person(item.full_name, item.parent_contact): item
                      for item in sorted(Student.objects.all(), key=lambda item: item.status == 'active')}
            for row in rows:
                if row['state'] == 'error':
                    continue
                try:
                    with transaction.atomic():
                        _enter(actor, row, groups, people, today)
                except ValidationError as exc:
                    row.update(state='error', error=' '.join(exc.messages))
                except (IntegrityError, Conflict):
                    row.update(state='error', error='Bu qatorni saqlab bo‘lmadi. Ma’lumotni tekshiring.')
            mark = services.digest([str(today), rows])
            states = {row['state'] for row in rows}
            if shown != mark or 'error' in states or states == {'there'}:
                raise _TakeBack
    except _TakeBack:
        return rows, mark, False
    return rows, mark, True


@management_required
@require_http_methods(['GET', 'POST'])
def page(request):
    context, status = {'columns': COLUMNS, 'limit': LIMIT, 'text': request.POST.get('text', '')}, 200
    if request.method == 'POST':
        shown = request.POST.get('shown')
        try:
            rows, mark, saved = enter(actor=request.user, text=context['text'], shown=shown)
        except (ValidationError, csv.Error) as exc:
            context['error'], status = ' '.join(getattr(exc, 'messages', ['Ro‘yxatni o‘qib bo‘lmadi. Excel’dan qayta nusxalang.'])), 400
        else:
            fresh = [row for row in rows if row['state'] in ('new', 'join')]
            if saved:
                messages.success(request, f'{len(fresh)} ta o‘quvchi guruhlarga kiritildi.')
                return redirect('academics:list', kind='students')
            wrong = [row for row in rows if row['state'] == 'error']
            context.update(rows=wrong + [row for row in rows if row['state'] != 'error'], wrong=len(wrong), fresh=len(fresh),
                there=len(rows) - len(wrong) - len(fresh), total=sum(row['amount'] for row in fresh), mark=mark, changed=bool(shown))
            status = 409 if shown else 200
    return render(request, 'billing/import.html', context, status=status)
