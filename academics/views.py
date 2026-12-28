from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from accounts.models import User
from accounts.policies import management_required
from .form_errors import add_form_errors
from . import forms, selectors, services
from .models import AuditEvent, Course, Enrollment, Group, Room, Student, TeacherProfile, TeachingAssignment

KINDS = {
    'courses': (Course, forms.CourseForm, 'Kurslar', ['name', 'description']),
    'rooms': (Room, forms.RoomForm, 'Xonalar', ['name']),
    'groups': (Group, forms.GroupForm, 'Guruhlar', ['name', 'course__name']),
    'students': (Student, forms.StudentForm, 'O‘quvchilar', ['full_name', 'internal_code']),
}

GUIDANCE = {
    'courses': ('Kurs', 'Kurs — ta’lim yo‘nalishi', 'Bu yerda yo‘nalish va standart narx yaratiladi. O‘qituvchi, o‘quvchi va jadval guruhga biriktiriladi.', 'Kursni saqlang, so‘ng Guruhlar bo‘limida shu kurs uchun guruh oching.'),
    'rooms': ('Xona', 'Dars o‘tiladigan joy', 'Xona sig‘imi jadvaldagi guruh sig‘imiga mos bo‘lishi kerak.', 'Guruh dars jadvalida xonani tanlang.'),
    'groups': ('Guruh', 'Birga o‘qiydigan o‘quvchilar', 'Kurs, o‘qituvchi, kunlar, vaqt va xonani bir joyda belgilang. Saqlanganda darslar avtomatik yaratiladi.', 'O‘quvchi yaratayotganda shu guruhni tanlang — u darhol guruh darslariga va o‘qituvchi jurnaliga qo‘shiladi.'),
    'students': ('O‘quvchi', 'O‘quvchi ma’lumotlari', 'ID raqamni tizim o‘zi beradi (masalan, SLC-00001). Kontaktlar faqat boshqaruv uchun ko‘rinadi.', 'Guruhni shu formaning o‘zida tanlasangiz, o‘quvchi bugundan guruhga qo‘shiladi.'),
}


def _config(kind):
    from django.http import Http404
    if kind not in KINDS:
        raise Http404
    return KINDS[kind]


def _catalog_list(request, kind, model, qs, query, state):
    # Owner 2026-12-21: courses and rooms read like the other management tables.
    from datetime import timedelta
    from django.db.models import Count
    from django.utils import timezone
    today = timezone.localdate()
    if model == Course:
        open_group = Q(group__status__in=['draft', 'active'])
        current = open_group & Q(group__enrollments__join_date__lte=today) & (
            Q(group__enrollments__leave_date__isnull=True) | Q(group__enrollments__leave_date__gte=today))
        qs = qs.annotate(groups=Count('group', filter=open_group, distinct=True),
                         pupils=Count('group__enrollments__student', filter=current, distinct=True))
    else:
        monday = today - timedelta(days=today.weekday())
        qs = qs.annotate(week_lessons=Count('lessonsession', distinct=True, filter=Q(
            lessonsession__local_date__range=(monday, monday + timedelta(days=6))) & ~Q(lessonsession__status='cancelled')))
    counts = model.objects.aggregate(active=Count('pk', filter=Q(is_active=True)), archived=Count('pk', filter=Q(is_active=False)))
    page = Paginator(qs.order_by('name'), 25).get_page(request.GET.get('page'))
    return render(request, 'academics/catalog_list.html', {
        'page': page, 'kind': kind, 'query': query, 'state': state, 'counts': counts,
        'title': KINDS[kind][2], 'create_label': GUIDANCE[kind][0] + ' qo‘shish',
        'description': {'courses': 'Markazda o‘qitiladigan fanlar va ularning standart oylik narxi. Guruh ochishda narx shu yerdan olinadi.',
                        'rooms': 'Dars o‘tiladigan xonalar va sig‘imi. Dars jadvalini tuzishda xona tanlanadi.'}[kind]})


@management_required
@require_GET
def record_list(request, kind):
    model, _, title, fields = _config(kind)
    query = request.GET.get('q', '').strip()[:100]
    qs = model.objects.all()
    if model == Group:
        qs = qs.select_related('course')
    state = request.GET.get('state', 'current')
    if state not in ('current', 'archived', 'all'):
        state = 'current'
    if state == 'current':
        qs = qs.filter(is_active=True) if model in (Course, Room) else qs.exclude(status='archived')
    elif state == 'archived':
        qs = qs.filter(is_active=False) if model in (Course, Room) else qs.filter(status='archived')
    if query:
        condition = Q()
        for field in fields:
            condition |= Q(**{field + '__icontains': query})
        qs = qs.filter(condition)
    if model in (Course, Room):
        return _catalog_list(request, kind, model, qs, query, state)
    page = Paginator(qs, 25).get_page(request.GET.get('page'))
    return render(request, 'academics/list.html', {'page': page, 'title': title, 'kind': kind,
                                                  'query': query, 'state': state, 'create_label': GUIDANCE[kind][0] + ' yaratish',
                                                  'description': GUIDANCE[kind][2]})


@management_required
@require_http_methods(['GET', 'POST'])
def record_edit(request, kind, pk=None):
    model, form_class, title, _ = _config(kind)
    obj = get_object_or_404(model, pk=pk) if pk else None
    initial = {}
    return_group = None
    if kind == 'students' and request.GET.get('group'):
        from uuid import UUID
        from django.http import Http404
        try:
            group_id = UUID(request.GET['group'])
        except ValueError:
            raise Http404 from None
        return_group = get_object_or_404(Group, pk=group_id, status__in=['draft', 'active'])
    if kind == 'groups' and not pk and request.method == 'GET' and request.GET.get('course'):
        from uuid import UUID
        from django.http import Http404
        try:
            course_id = UUID(request.GET['course'])
        except ValueError:
            raise Http404 from None
        course = get_object_or_404(Course, pk=course_id, is_active=True)
        initial = {'course': course, 'monthly_price': course.monthly_price}
    if kind == 'groups' and not pk and request.method == 'GET' and request.GET.get('starts_at'):
        from .lesson_views import slot_initial
        slot = slot_initial(request)
        day, weekdays = slot.pop('date', None), slot.pop('days', None)
        initial.update(slot, **({'start_date': day.isoformat(), 'planned_weekdays': weekdays or [day.weekday()]} if day else {}))
    if return_group:
        initial['group'] = return_group
    guest = None
    if kind == 'students' and not pk and request.GET.get('player'):
        from portal import enrol
        guest = enrol.waiting_guest(request.GET['player'])
        initial.update(enrol.initial(guest))
    form = form_class(request.POST if request.method == 'POST' else None, instance=obj, initial=initial)
    status = 200
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data.copy()
        expected = data.pop('expected_version', None)
        teacher, join_group = data.pop('teacher', None), data.pop('group', None)
        timetable = {key: data.pop(key, None) for key in ('room', 'starts_at', 'ends_at')}
        try:
            # Owner 2026-12-21: a new group gets its teacher and a new student joins a group in the same step;
            # one transaction, so a refused assignment or enrollment leaves nothing half-created.
            with transaction.atomic():
                obj = services.save_record(actor=request.user, model=model, data=data, pk=pk, expected_version=expected)
                if teacher:
                    services.add_assignment(actor=request.user, group_id=obj.pk, teacher=teacher,
                                            start_date=obj.start_date, end_date=obj.end_date)
                if teacher and all(timetable.values()) and obj.status == Group.Status.ACTIVE:
                    from datetime import timedelta
                    from django.utils import timezone
                    from . import lessons
                    first = max(timezone.localdate(), obj.start_date)
                    last = min(obj.end_date or first + timedelta(days=365), first + timedelta(days=365))
                    lessons.create_schedules(actor=request.user, weekdays=obj.planned_weekdays, group_id=obj.pk,
                        room_id=timetable['room'].pk, start_date=first, end_date=last,
                        starts_at=timetable['starts_at'], ends_at=timetable['ends_at'])
                if join_group:
                    from django.utils import timezone
                    services.add_enrollment(actor=request.user, group_id=join_group.pk, student=obj,
                                            join_date=max(timezone.localdate(), join_group.start_date))
                if guest:
                    enrol.link(actor=request.user, guest_id=guest.pk, student=obj)
        except (ValidationError, IntegrityError, services.Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            messages.success(request, 'Ma’lumot saqlandi.')
            _bill_messages(request, obj.bills)
            if guest:
                messages.success(request, f'{obj.full_name}: ilovadagi natijalari o‘zida qoldi. Endi unga ilova parolini bering.')
                return redirect('academics:detail', kind='students', pk=obj.pk)
            if join_group:
                messages.success(request, f'{obj.full_name} «{join_group.name}» guruhiga qo‘shildi.')
                return redirect('academics:detail', kind='groups', pk=join_group.pk)
            if return_group:
                return redirect(reverse('academics:relation-add', args=[return_group.pk, 'enrollments']) + '?student=' + str(obj.pk))
            return redirect('academics:detail', kind=kind, pk=obj.pk)
    elif request.method == 'POST':
        status = 400
    singular, guidance_title, guidance_text, next_hint = GUIDANCE[kind]
    return render(request, 'academics/form.html', {'form': form, 'title': singular + (' tahrirlash' if pk else ' yaratish'),
                                                  'guidance_title': guidance_title, 'guidance_text': guidance_text, 'next_hint': next_hint,
                                                  'hint': enrol.hint(guest) if guest else '',
                                                  'back': reverse('portal:leads') if guest else (reverse('academics:relation-add', args=[return_group.pk, 'enrollments'])
                                                           if return_group else reverse('academics:list', kwargs={'kind': kind}))}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def record_detail(request, kind, pk):
    model, _, title, _ = _config(kind)
    obj = get_object_or_404(model, pk=pk)
    context = {'obj': obj, 'kind': kind, 'title': title}
    if model == Group:
        from .group_workspace import workspace
        context.update(workspace(obj, request.GET))
        status = 200
        owner = request.user.role == request.user.Role.SUPERADMIN
        # D40: the owner sees the roster only; daily attendance and coins stay with the admin.
        if request.method == 'POST' or (context['tab'] == 'students' and not owner):
            from .teacher_workspace import workspace as daily_workspace
            daily = daily_workspace(request, obj.pk, management_group=obj)
            if not isinstance(daily, dict):
                return daily
            status = daily.pop('status')
            context.update(daily)
            context['tab'] = 'students'
        return render(request, 'academics/group_detail.html', context, status=status)
    if request.method == 'POST':
        from django.http import HttpResponseNotAllowed
        return HttpResponseNotAllowed(['GET'])
    if model == Student:
        from gamification.models import CoinWallet
        from portal.models import StudentAccess
        from portal.services import freeze_ends
        context['enrollments'] = obj.enrollments.select_related('group')
        context['coin_balance'] = CoinWallet.objects.filter(pk=obj.pk).values_list('balance', flat=True).first() or 0
        context['freeze_ends'] = freeze_ends(obj)
        context['access'] = StudentAccess.objects.filter(pk=obj.pk).first()
    return render(request, 'academics/detail.html', context)


ENDS = {
    'students': 'Bugun oxirgi kun bo‘ladi: o‘quvchi guruhlaridan chiqadi, hisobi o‘qigan darslariga qarab kamayadi, coinlari 1 oyga muzlaydi.',
    'groups': 'Bugun oxirgi kun bo‘ladi: keyingi darslar bekor bo‘ladi, o‘quvchilar guruhdan chiqadi va hisoblari o‘tilgan darslarga qarab kamayadi.',
}


def _bill_messages(request, bills):
    """Say what happened to the money: a changed bill must never be a surprise."""
    done = [row for row in bills if row[2] is not None]
    if len(done) > 3:
        messages.success(request, f'{len(done)} ta hisob o‘qilgan darslarga qarab kamaytirildi.')
    else:
        for invoice, before, after in done:
            messages.success(request, f'{invoice.billing_month:%m.%Y} hisobi: {before:,} → {after:,} so‘m.'.replace(',', ' '))
    for invoice, _, after in bills:
        if after is None:
            messages.error(request, f'{invoice.enrollment.student.full_name}: {invoice.billing_month:%m.%Y} hisobi oldin qo‘lda '
                'tuzatilgan yoki narxi o‘zgargan. To‘lovlar bo‘limida o‘zingiz tekshiring.')


@management_required
@require_http_methods(['GET', 'POST'])
def record_archive(request, kind, pk, left=False):
    model, _, _, _ = _config(kind)
    obj = get_object_or_404(model, pk=pk)
    form = forms.ArchiveForm(request.POST if request.method == 'POST' else None,
                             initial={'expected_version': obj.version})
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            obj = services.archive_record(actor=request.user, model=model, pk=pk, **({'status': Student.Status.LEFT} if left else {}),
                **form.cleaned_data)
        except (ValidationError, services.Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            _bill_messages(request, obj.bills)
            return redirect('academics:detail', kind=kind, pk=pk)
    if left:
        form.fields['reason'].label = 'Ketish sababi'
    return render(request, 'academics/form.html', {'form': form, 'title': f'Markazdan ketdi: {obj.full_name}' if left else f'Arxivlash: {obj}',
                                                  'hint': ENDS.get(kind), 'submit_label': 'Ketdi' if left else 'Arxivlash',
                                                  'back': reverse('academics:detail', kwargs={'kind': kind, 'pk': pk})}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def add_relation(request, group_id, relation):
    if relation not in ('assignments', 'enrollments'):
        from django.http import Http404
        raise Http404
    group = get_object_or_404(Group, pk=group_id)
    assignment = relation == 'assignments'
    from django.utils import timezone
    first_date = max(timezone.localdate(), group.start_date)
    initial = {'start_date': first_date} if assignment else {'join_date': first_date, 'student': request.GET.get('student')}
    form = (forms.AssignmentForm if assignment else forms.EnrollmentForm)(
        request.POST if request.method == 'POST' else None, initial=initial)
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            (services.add_assignment if assignment else services.add_enrollment)(actor=request.user, group_id=group.pk, **form.cleaned_data)
        except (ValidationError, IntegrityError) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('academics:detail', kind='groups', pk=group.pk)
    elif request.method == 'POST':
        status = 400
    contact_edit_url = ''
    if not assignment:
        selected = form.cleaned_data.get('student') if form.is_bound else None
        if selected is None and request.method == 'GET' and request.GET.get('student'):
            from uuid import UUID
            try:
                selected = Student.objects.filter(pk=UUID(request.GET['student'])).first()
            except ValueError:
                selected = None
        if selected and not selected.parent_contact_complete:
            contact_edit_url = reverse('academics:edit', args=['students', selected.pk]) + '?group=' + str(group.pk)
    return render(request, 'academics/form.html', {'form': form, 'title': f'{group.name} · ' + ('O‘qituvchi biriktirish' if assignment else 'O‘quvchi qo‘shish'),
        'contact_edit_url': contact_edit_url,
        'hint': 'Oxirgi sana shu davrga kiradi. Eski yozuvlar tarix sifatida saqlanadi.',
        'intro': 'Guruhga biriktiriladigan o‘qituvchini tanlang.' if assignment else 'Mavjud o‘quvchini tanlang yoki yangi o‘quvchi yarating.',
        'extra_action_url': '' if assignment else reverse('academics:create', args=['students']) + '?group=' + str(group.pk),
        'extra_action_label': 'Yangi o‘quvchi yaratish',
        'guidance_title': 'Biriktirish sanasi',
        'guidance_text': ('Boshlanish sanasi guruhga qo‘shiladigan kunni bildiradi. Oxirgi sanani bilmasangiz bo‘sh qoldiring.'
            if assignment else 'Qo‘shilgan sana bugun yoki kelajakda bo‘ladi. Shu sanadan boshlab hali tugamagan darslar ro‘yxatiga o‘quvchi qo‘shiladi, o‘tgan darslar o‘zgarmaydi.'),
        'back': reverse('academics:detail', kwargs={'kind': 'groups', 'pk': group.pk})}, status=status)


@management_required
@require_http_methods(['GET', 'POST'])
def close_relation(request, relation, pk):
    if relation not in ('assignments', 'enrollments'):
        from django.http import Http404
        raise Http404
    model = TeachingAssignment if relation == 'assignments' else Enrollment
    obj = get_object_or_404(model, pk=pk)
    form = forms.CloseForm(request.POST if request.method == 'POST' else None, initial={'expected_version': obj.version})
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            obj = services.close_period(actor=request.user, model=model, pk=pk, **form.cleaned_data)
        except (ValidationError, IntegrityError, services.Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            _bill_messages(request, obj.bills)
            return redirect('academics:detail', kind='groups', pk=obj.group_id)
    return render(request, 'academics/form.html', {'form': form, 'title': 'Davrni yakunlash',
        'hint': ('Oxirgi sana ham faol kun hisoblanadi. Keyingi teacher davri ertasi kuni boshlanadi.'
            if model == TeachingAssignment else 'Oxirgi sana ham faol kun. Undan keyingi rejalashtirilgan darslarda faqat natijasi kiritilmagan satrlar olib tashlanadi. Shu oy hisobi o‘qigan darslariga qarab kamayadi.'),
        'back': reverse('academics:detail', kwargs={'kind': 'groups', 'pk': obj.group_id})}, status=status)


@management_required
@require_GET
def teachers(request):
    qs = User.objects.filter(role='TEACHER').order_by('first_name', 'username')
    query = request.GET.get('q', '').strip()[:100]
    if query:
        qs = qs.filter(Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(username__icontains=query))
    from reporting.payroll import current_rates
    page = Paginator(qs, 25).get_page(request.GET.get('page'))
    rates = current_rates([teacher.pk for teacher in page])
    for teacher in page:
        teacher.rate = rates.get(teacher.pk)
    return render(request, 'academics/teachers.html', {'page': page, 'query': query})


@management_required
@require_http_methods(['GET', 'POST'])
def teacher_edit(request, pk):
    teacher = get_object_or_404(User, pk=pk, role='TEACHER')
    profile = TeacherProfile.objects.filter(user=teacher).first()
    form = forms.TeacherForm(request.POST if request.method == 'POST' else None, initial={
        'first_name': teacher.first_name, 'last_name': teacher.last_name,
        'private_contact': profile.private_contact if profile else '', 'notes': profile.notes if profile else '',
        'expected_version': profile.version if profile else 0,
    })
    status = 200
    if request.method == 'POST' and form.is_valid():
        try:
            services.save_teacher(actor=request.user, teacher_id=pk, **form.cleaned_data)
        except (ValidationError, services.Conflict) as exc:
            status = add_form_errors(form, exc)
        else:
            return redirect('academics:teachers')
    return render(request, 'academics/form.html', {'form': form, 'title': 'O‘qituvchi profili', 'back': reverse('academics:teachers')}, status=status)


def _teacher(request):
    if request.user.role != 'TEACHER':
        raise PermissionDenied


@login_required
@require_GET
def teaching_groups(request):
    _teacher(request)
    return render(request, 'academics/teaching_groups.html', {'groups': selectors.teacher_group_rows(request.user)})


@login_required
@require_http_methods(['GET', 'POST'])
def teaching_group(request, pk):
    _teacher(request)
    from .learning import SECTIONS
    from .teacher_workspace import workspace
    context = workspace(request, pk)
    if not isinstance(context, dict):
        return context
    from billing.selectors import payment_marks
    marks = payment_marks(row['student_id'] for row in context['group']['students'])
    for row in context['group']['students']:
        row['pay'] = marks.get(str(row['student_id']))
    return render(request, 'academics/teaching_group.html',
                  {**context, 'sections': SECTIONS, 'info': selectors.teacher_group_info(request.user, pk)},
                  status=context['status'])


@login_required
@require_GET
def teaching_student(request, pk):
    _teacher(request)
    return render(request, 'academics/teaching_student.html', {'student': selectors.teacher_student_detail(request.user, pk)})


@management_required
@require_GET
def audit_list(request):
    page = Paginator(AuditEvent.objects.select_related('actor'), 25).get_page(request.GET.get('page'))
    for event in page:
        event.label = AUDIT_ACTIONS.get(event.action, event.action)
        event.entity_label = AUDIT_ENTITIES.get(event.entity, event.entity)
    return render(request, 'academics/audit.html', {'page': page})


# Plain Uzbek labels for the audit list (owner review 2026-12-21); unknown codes fall back to the raw code.
AUDIT_ACTIONS = {
    'group.closed': 'Guruh yopildi', 'enrollment.removed': 'Guruhga qo‘shish bekor qilindi', 'created': 'Yaratildi', 'updated': 'Tahrirlandi', 'archived': 'Arxivlandi',
    'assigned': 'O‘qituvchi biriktirildi', 'enrolled': 'Guruhga qo‘shildi', 'period.closed': 'Davr yakunlandi',
    'teacher.updated': 'O‘qituvchi ma’lumoti yangilandi', 'schedule.created': 'Jadval tuzildi',
    'lesson.created': 'Dars yaratildi', 'lesson.cancelled': 'Dars bekor qilindi',
    'lesson.teacher_changed': 'Dars o‘qituvchisi almashdi', 'attendance.saved': 'Davomat saqlandi',
    'learning.grades.saved': 'Baholar saqlandi', 'learning.material.saved': 'Dars materiali saqlandi',
    'coin.award': 'Coin berildi', 'coin.deduct': 'Coin ayirildi', 'coin.cancel': 'Coin bekor qilindi',
    'coin.redeem': 'Coin sovg‘aga almashtirildi', 'coin.catalog-reward': 'Sovg‘a katalogi yangilandi',
    'billing.payment': 'To‘lov qabul qilindi', 'billing.invoice': 'Oylik hisob yaratildi',
    'billing.reprice': 'Hisob qayta hisoblandi', 'billing.adjust': 'Hisob tuzatildi', 'billing.refund': 'Pul qaytarildi',
    'billing.freeze': 'O‘qish muzlatildi', 'billing.terms': 'Tarif belgilandi',
    'billing.salary-agreement': 'Maosh kelishuvi saqlandi', 'billing.cash-entry': 'Xarajat yoki maosh to‘lovi',
    'billing.report-snapshot': 'Oylik hisobot yopildi', 'payroll.sync': 'Maosh hisoblandi',
}
AUDIT_ENTITIES = {
    'group': 'Guruh', 'student': 'O‘quvchi', 'course': 'Kurs', 'room': 'Xona', 'teacherprofile': 'O‘qituvchi',
    'teachingassignment': 'O‘qituvchi biriktiruvi', 'enrollment': 'Guruhdagi o‘quvchi',
    'lessonschedule': 'Dars jadvali', 'lessonsession': 'Dars', 'coinentry': 'Coin', 'reward': 'Sovg‘a',
    'redemption': 'Sovg‘a almashuvi', 'payment': 'To‘lov', 'invoice': 'Oylik hisob',
    'invoiceadjustment': 'Hisob tuzatishi', 'refund': 'Pul qaytarish', 'enrollmentfreeze': 'Muzlatish',
    'billingterms': 'Tarif', 'salaryagreement': 'Maosh kelishuvi', 'cashentry': 'Kassa yozuvi',
    'reportsnapshot': 'Oylik hisobot', 'payrollsource': 'Maosh',
}
