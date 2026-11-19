from uuid import UUID

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.core.validators import URLValidator
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from accounts.models import User
from . import lessons
from .models import Group, LessonExam, SessionRoster, StudyMaterial
from .selectors import current_groups
from .services import Conflict, _audit, _version
from .views import _errors


SECTIONS = {
    'topics': 'Dars mavzulari',
    'grades': 'Baholar',
    'materials': 'Darslar va materiallar',
    'exams': 'Imtihonlar',
}


class VersionedForm(forms.Form):
    expected_version = forms.IntegerField(min_value=1, widget=forms.HiddenInput)


class TopicForm(VersionedForm):
    topic = forms.CharField(label='Dars mavzusi', max_length=180, required=False)


class ScoreForm(VersionedForm):
    def __init__(self, data, *, session, rows, field, exam_title=None):
        initial = {'expected_version': session.version, 'title': exam_title}
        initial.update({f'score_{row.pk}': getattr(row, field) for row in rows})
        super().__init__(data, initial=initial)
        if exam_title is not None:
            self.fields['title'] = forms.CharField(label='Imtihon nomi', max_length=150)
        for row in rows:
            self.fields[f'score_{row.pk}'] = forms.IntegerField(
                label=row.student.full_name, min_value=0, max_value=100, required=False)


class MaterialForm(forms.ModelForm):
    url = forms.URLField(label='Havola', max_length=1000, assume_scheme='https',
                         validators=[URLValidator(schemes=['http', 'https'])])
    expected_version = forms.IntegerField(min_value=1, required=False, widget=forms.HiddenInput)

    class Meta:
        model = StudyMaterial
        fields = ['kind', 'title', 'url', 'archived']
        labels = {'kind': 'Turi', 'title': 'Nomi', 'archived': 'Arxivlangan'}

    def __init__(self, data, *, instance):
        super().__init__(data, instance=instance)
        if instance:
            self.fields['expected_version'].required = True
            self.initial['expected_version'] = instance.version
        else:
            del self.fields['archived']


def _key(request, name):
    value = request.GET.get(name)
    if not value:
        return None
    try:
        return UUID(value)
    except ValueError as exc:
        raise Http404 from exc


def _group(actor, pk):
    if not actor.is_active or actor.role != User.Role.TEACHER:
        raise PermissionDenied
    return get_object_or_404(current_groups(actor).values('id', 'name'), pk=pk)


def _materials(request, actor, group, url):
    materials = StudyMaterial.objects.filter(group_id=group['id'])
    key = _key(request, 'material')
    material = get_object_or_404(materials, pk=key) if key else None
    data = request.POST if request.method == 'POST' else None
    form = MaterialForm(data, instance=material)
    status = 400 if data is not None else 200
    if data is not None and form.is_valid():
        try:
            if material:
                _version(material, form.cleaned_data['expected_version'])
            with transaction.atomic():
                record = form.save(commit=False)
                record.group_id = group['id']
                if material:
                    record.version += 1
                record.save()
                _audit(actor, record, 'learning.material.saved', form.changed_data)
        except (Conflict, IntegrityError) as exc:
            status = _errors(form, exc)
        else:
            messages.success(request, 'Havola saqlandi.')
            return redirect(url)
    return {'form': form, 'material': material, 'status': status,
            'page': Paginator(materials, 20).get_page(request.GET.get('page'))}


def _session_form(data, section, session, today):
    if section == 'topics':
        return TopicForm(data, initial={'topic': session.topic, 'expected_version': session.version}), []
    exam = LessonExam.objects.filter(session=session).first() if section == 'exams' else None
    rows = []
    if session.local_date <= today:
        rows = list(session.roster.select_related('student').only(
            'student__full_name', 'grade', 'exam_score').order_by('student__full_name', 'pk'))
    field = 'grade' if section == 'grades' else 'exam_score'
    title = None if section == 'grades' else (exam.title if exam else '')
    return ScoreForm(data, session=session, rows=rows, field=field, exam_title=title), rows


def _save_session(actor, section, form, session, rows):
    _version(session, form.cleaned_data['expected_version'])
    changes = []
    if section == 'topics':
        topic = form.cleaned_data['topic']
        if topic != session.topic:
            session.topic = topic
            changes.append('topic')
    else:
        if section == 'exams':
            exam, created = LessonExam.objects.get_or_create(
                session=session, defaults={'title': form.cleaned_data['title']})
            if not created and exam.title != form.cleaned_data['title']:
                exam.title = form.cleaned_data['title']
                exam.save(update_fields=['title'])
                changes.append('title')
            elif created:
                changes.append('title')
        field = 'grade' if section == 'grades' else 'exam_score'
        changed = []
        for row in rows:
            key = f'score_{row.pk}'
            if key not in form.data:
                continue
            score = form.cleaned_data[key]
            if score != getattr(row, field):
                setattr(row, field, score)
                changed.append(row)
        if changed:
            SessionRoster.objects.bulk_update(changed, [field])
            changes.append(field)
    if changes:
        session.version += 1
        session.save(update_fields=['topic', 'version', 'updated_at'])
        _audit(actor, session, f'learning.{section}.saved', changes)


def _sessions(request, actor, group, section, url):
    today = lessons.tashkent_today()
    sessions = lessons.visible_sessions(actor).filter(group_id=group['id']).exclude(status='cancelled')
    if section == 'grades':
        sessions = sessions.filter(local_date__lte=today)
    key = _key(request, 'lesson')
    data = request.POST if request.method == 'POST' else None
    if data is not None and key is None:
        raise Http404
    fields = ['id', 'local_date', 'starts_at', 'topic']
    if section == 'exams':
        fields.append('exam__title')
    page = Paginator(sessions.order_by('-local_date', 'starts_at', 'pk').values(*fields), 15).get_page(
        request.GET.get('page'))
    if not key:
        return {'page': page, 'status': 200}
    selected = sessions.only('id', 'local_date', 'starts_at', 'topic', 'version')
    if data is not None:
        selected = selected.select_for_update(no_key=True)
    session = get_object_or_404(selected, pk=key)
    form, rows = _session_form(data, section, session, today)
    status = 400 if data is not None else 200
    if data is not None and form.is_valid():
        try:
            with transaction.atomic():
                _save_session(actor, section, form, session, rows)
        except (Conflict, IntegrityError, ValidationError) as exc:
            status = _errors(form, exc)
        else:
            messages.success(request, 'Ma’lumot saqlandi.')
            return redirect(f'{url}?lesson={session.pk}')
    return {'page': page, 'session': session, 'form': form, 'status': status,
            'future_exam': section == 'exams' and session.local_date > today, 'has_roster': bool(rows)}


@login_required
@require_http_methods(['GET', 'POST'])
def group_learning(request, pk, section):
    if section not in SECTIONS:
        raise Http404
    actor = request.user
    url = reverse('academics:group-learning', args=[pk, section])
    if request.method == 'POST':
        with transaction.atomic():
            # The order matches teacher coin awards and assignment changes.
            get_object_or_404(Group.objects.select_for_update(no_key=True).only('id'), pk=pk)
            actor = User.objects.select_for_update(no_key=True).get(pk=actor.pk)
            group = _group(actor, pk)
            result = (_materials(request, actor, group, url) if section == 'materials'
                      else _sessions(request, actor, group, section, url))
    else:
        group = _group(actor, pk)
        result = (_materials(request, actor, group, url) if section == 'materials'
                  else _sessions(request, actor, group, section, url))
    if not isinstance(result, dict):
        return result
    status = result.pop('status')
    return render(request, 'academics/group_learning.html', {
        **result, 'group': group, 'section': section, 'sections': SECTIONS, 'title': SECTIONS[section],
    }, status=status)
