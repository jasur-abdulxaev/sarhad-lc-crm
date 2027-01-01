from datetime import time

from django import forms

from accounts.models import User
from .models import WEEKDAYS, Course, Group, Room, SessionRoster, Student


OPENS, CLOSES = time(8), time(20)  # working hours of the centre (D64)


def time_widget():
    return forms.TimeInput(attrs={'type': 'time', 'min': f'{OPENS:%H:%M}', 'max': f'{CLOSES:%H:%M}'}, format='%H:%M')


def check_hours(form, data):
    for name in ('starts_at', 'ends_at'):
        if data.get(name) and not OPENS <= data[name] <= CLOSES:
            form.add_error(name, f'Markaz {OPENS:%H:%M} dan {CLOSES:%H:%M} gacha ishlaydi. Shu oraliqdagi vaqtni kiriting.')


DATE_WIDGET = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')


def attendance_field(*, label, mark, widget=None):
    choices = SessionRoster.MARK_OPTIONS
    if mark == SessionRoster.Mark.UNMARKED:
        choices = ((SessionRoster.Mark.UNMARKED, SessionRoster.Mark.UNMARKED.label), *choices)
    return forms.ChoiceField(label=label, choices=choices, initial=SessionRoster.display_mark(mark), widget=widget)


class RecordForm(forms.ModelForm):
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def _post_clean(self):
        # ModelForm checks DB constraints itself; show their technical names as plain words on the field.
        super()._post_clean()
        from django.core.exceptions import NON_FIELD_ERRORS
        from .form_errors import _plain
        general = self._errors.get(NON_FIELD_ERRORS) if self._errors else None
        if not general:
            return
        keep, moved = [], []
        for message in general:
            field, text = _plain(message)
            (moved if field in self.fields else keep).append((field, text if field in self.fields else message))
        if not moved:
            return
        if keep:
            self._errors[NON_FIELD_ERRORS] = self.error_class([text for _, text in keep], error_class='nonfield')
        else:
            del self._errors[NON_FIELD_ERRORS]
        for field, text in moved:
            self.add_error(field, text)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['expected_version'].initial = self.instance.version
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs['rows'] = 3
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')


class CourseForm(RecordForm):
    is_active = forms.BooleanField(
        required=False, initial=True, label='Foydalanish holati',
        widget=forms.Select(choices=[(True, 'Faol — yangi guruhlar uchun ochiq'), (False, 'Faol emas — yangi guruhlar uchun yopiq')]),
        help_text='Faol kursdan yangi faol guruh ochishda foydalaniladi. Faol emas holati avvalgi guruhlar va to‘lov tarixini o‘chirmaydi.',
    )

    class Meta:
        model = Course
        fields = ['name', 'description', 'monthly_price', 'is_active']
        labels = {'name': 'Kurs nomi', 'description': 'Qisqa tavsif', 'monthly_price': 'Standart oylik narx (so‘m)'}
        widgets = {'name': forms.TextInput(attrs={'placeholder': 'Masalan, Ingliz tili'}),
                   'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Kurs kimlar uchun va nimalar o‘rgatiladi?'}),
                   'monthly_price': forms.NumberInput(attrs={'placeholder': 'Masalan, 500000'})}
        help_texts = {'monthly_price': 'Yangi guruh tarifi uchun asosiy narx. Bepul kurs bo‘lsa 0 kiriting. Bu yerda to‘lov yoki hisob-faktura yaratilmaydi.'}


class RoomForm(RecordForm):
    is_active = forms.BooleanField(required=False, initial=True, label='Foydalanish holati',
        widget=forms.Select(choices=[(True, 'Faol — darslar uchun ochiq'), (False, 'Faol emas — foydalanilmaydi')]),
        help_text='Faol emas xona yangi jadval uchun ishlatilmaydi. Oldingi darslar tarixi saqlanadi.')

    class Meta:
        model = Room
        fields = ['name', 'capacity', 'is_active']


class GroupForm(RecordForm):
    planned_weekdays = forms.TypedMultipleChoiceField(label='Dars kunlari', coerce=int,
        choices=tuple(enumerate(WEEKDAYS)), widget=forms.CheckboxSelectMultiple(attrs={'class': 'weekday-options'}),
        error_messages={'required': 'Kamida bitta dars kunini tanlang.'},
        help_text='Darslar shu kunlarda bo‘ladi.')

    teacher = forms.ModelChoiceField(label='O‘qituvchi', queryset=User.objects.none(), required=False,
        help_text='Guruh shu o‘qituvchiga guruh boshlangan sanadan biriktiriladi.')
    room = forms.ModelChoiceField(label='Xona', queryset=Room.objects.none(), required=False)
    starts_at = forms.TimeField(label='Dars boshlanishi', required=False, widget=time_widget())
    ends_at = forms.TimeField(label='Dars tugashi', required=False, widget=time_widget(),
        help_text='Darslar tanlangan kunlarda shu vaqtda, guruh tugash sanasigacha (bo‘lmasa bir yilga) avtomatik yaratiladi.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Owner 2026-12-21: pick the teacher while creating the group; later changes go through assignments.
        if self.instance._state.adding:
            teachers = User.objects.filter(role='TEACHER', is_active=True).order_by('first_name', 'username')
            self.fields['teacher'].queryset = teachers
            self.fields['teacher'].required = teachers.exists()
            self.fields['teacher'].label_from_instance = lambda user: user.get_full_name() or user.username
            if not teachers.exists():
                self.fields['teacher'].help_text = 'Hali o‘qituvchi yo‘q. O‘qituvchilar bo‘limida yarating yoki keyin biriktiring.'
            self.fields['monthly_price'].required = False
            self.fields['monthly_price'].help_text = 'Bo‘sh qoldirsangiz, kursning standart narxi olinadi.'
            # Owner 2026-12-21: group, teacher and weekly timetable in one form.
            self.fields['room'].queryset = Room.objects.filter(is_active=True).order_by('name')
            self.fields['room'].label_from_instance = lambda room: f'{room.name} · {room.capacity} o‘rin'
            # Required for an active group (checked in clean); a draft group may leave them empty.
            for name in ('teacher', 'room', 'starts_at', 'ends_at'):
                self.fields[name].hide_optional = True
            self.fields['status'].initial = Group.Status.ACTIVE
            self.fields['status'].help_text = 'Faol guruh darhol darslar bilan ochiladi. Tayyorlanayotgan guruhda o‘qituvchi, vaqt va xona keyin belgilanishi mumkin.'
            self.order_fields(['name', 'course', 'teacher', 'start_date', 'end_date', 'planned_weekdays',
                               'starts_at', 'ends_at', 'room', 'capacity', 'monthly_price', 'status'])
        else:
            for name in ('teacher', 'room', 'starts_at', 'ends_at'):
                del self.fields[name]
        self.fields['course'].label = 'Kurs (fan)'
        self.fields['course'].help_text = 'Guruhda qaysi fan o‘qitiladi: Ingliz tili, Matematika va hokazo. Yangi kurs — Sozlamalar → Kurslar.'
        self.fields['course'].queryset = Course.objects.filter(is_active=True).order_by('name')
        weekdays = self.fields['planned_weekdays']
        weekdays.required = self.instance._state.adding or bool(self.instance.planned_weekdays)
        if weekdays.required:
            weekdays.help_text = 'Kamida bitta kunni tanlang. ' + weekdays.help_text

    def clean_planned_weekdays(self):
        return sorted(set(self.cleaned_data['planned_weekdays']))

    def clean(self):
        data = super().clean()
        if self.instance._state.adding and data.get('monthly_price') in (None, '') and data.get('course'):
            data['monthly_price'] = data['course'].monthly_price
        check_hours(self, data)
        if self.instance._state.adding and data.get('status') == Group.Status.ACTIVE:
            # An active group starts with its lessons; a draft group can get its timetable later.
            for name, message in (('teacher', 'Faol guruh uchun o‘qituvchini tanlang.'), ('room', 'Xonani tanlang.'),
                                  ('starts_at', 'Dars boshlanish vaqtini kiriting.'), ('ends_at', 'Dars tugash vaqtini kiriting.')):
                if not data.get(name) and name not in self.errors:
                    self.add_error(name, message)
            room, capacity = data.get('room'), data.get('capacity')
            if room and capacity and room.capacity < capacity:
                self.add_error('room', f'Xona sig‘imi ({room.capacity}) guruh sig‘imidan kichik.')
            if data.get('starts_at') and data.get('ends_at') and data['ends_at'] <= data['starts_at']:
                self.add_error('ends_at', 'Tugash vaqti boshlanishdan keyin bo‘lsin.')
        return data

    class Meta:
        model = Group
        fields = ['name', 'course', 'capacity', 'start_date', 'end_date', 'planned_weekdays', 'monthly_price', 'status']
        help_texts = {'monthly_price': 'Shu guruhning oylik tarifi. Kurs kartasidan guruh ochilganda standart narx olinadi; saqlashdan oldin tekshiring.',
                      'status': 'Faol guruhga o‘qituvchi va o‘quvchilar biriktiriladi. Tayyorlanayotgan guruh o‘qituvchi kabinetida ko‘rinmaydi.'}


class StudentForm(RecordForm):
    group = forms.ModelChoiceField(label='Guruh', queryset=Group.objects.none(), required=False,
        help_text='Tanlasangiz, o‘quvchi bugundan shu guruhga va uning o‘qituvchisiga qo‘shiladi.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance._state.adding:
            self.fields['group'].queryset = Group.objects.filter(status__in=['draft', 'active']).select_related('course').order_by('name')
            self.fields['group'].label_from_instance = lambda group: f'{group.name} · {group.course.name}'
        else:
            del self.fields['group']

    class Meta:
        model = Student
        fields = ['full_name', 'phone', 'parent_contact_name', 'parent_contact', 'notes', 'status']
        labels = {'phone': 'O‘quvchining telefoni'}
        widgets = {'parent_contact': forms.TextInput(attrs={'type': 'tel', 'placeholder': '+998 90 123 45 67', 'autocomplete': 'off'}),
                   'parent_contact_name': forms.TextInput(attrs={'placeholder': 'Ota yoki onaning ism-familiyasi', 'autocomplete': 'off'})}
        help_texts = {'parent_contact_name': 'Raqam kimga tegishli ekanini yozing. Ota yoki onadan bittasining kontakti yetarli.',
                      'parent_contact': 'Bu raqam va kontakt egasining ismi guruhga biriktirilgan o‘qituvchiga ham ko‘rinadi.'}



class AssignmentForm(forms.Form):
    teacher = forms.ModelChoiceField(label='O‘qituvchi', queryset=User.objects.none())
    start_date = forms.DateField(label='Boshlanish sanasi', widget=DATE_WIDGET)
    end_date = forms.DateField(label='Oxirgi faol sana (ixtiyoriy)', widget=DATE_WIDGET, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['teacher'].queryset = User.objects.filter(role='TEACHER', is_active=True).order_by('first_name', 'username')


class EnrollmentForm(forms.Form):
    student = forms.ModelChoiceField(label='O‘quvchi', queryset=Student.objects.filter(status='active'))
    join_date = forms.DateField(label='Qo‘shilgan sana', widget=DATE_WIDGET)
    leave_date = forms.DateField(label='Oxirgi o‘qish sanasi (ixtiyoriy)', widget=DATE_WIDGET, required=False)
    price_override = forms.IntegerField(label='Individual oylik tarif (ixtiyoriy)', min_value=0, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['student'].label_from_instance = lambda student: str(student) + (
            '' if student.parent_contact_complete else ' — ota-ona kontakti to‘ldirilmagan')


class CloseForm(forms.Form):
    end_date = forms.DateField(label='Oxirgi faol sana (shu kun ham kiradi)', widget=DATE_WIDGET)
    expected_version = forms.IntegerField(widget=forms.HiddenInput)
    reason = forms.CharField(label='Sabab', max_length=300)


class ArchiveForm(forms.Form):
    expected_version = forms.IntegerField(widget=forms.HiddenInput)
    reason = forms.CharField(label='Arxivlash sababi', max_length=300)


class TeacherForm(forms.Form):
    expected_version = forms.IntegerField(widget=forms.HiddenInput)
    first_name = forms.CharField(label='Ism', max_length=150)
    last_name = forms.CharField(label='Familiya', max_length=150, required=False)
    private_contact = forms.CharField(label='Kontakt (ixtiyoriy)', max_length=120, required=False)
    notes = forms.CharField(label='Ichki izoh', max_length=2000, widget=forms.Textarea(attrs={'rows': 3}), required=False)
