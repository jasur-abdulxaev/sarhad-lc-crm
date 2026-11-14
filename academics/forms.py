from django import forms

from accounts.models import User
from .models import Course, Group, Room, Student


DATE_WIDGET = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')


class RecordForm(forms.ModelForm):
    expected_version = forms.IntegerField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['expected_version'].initial = self.instance.version
        for name, field in self.fields.items():
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')


class CourseForm(RecordForm):
    class Meta:
        model = Course
        fields = ['name', 'description', 'monthly_price', 'is_active']


class RoomForm(RecordForm):
    class Meta:
        model = Room
        fields = ['name', 'capacity', 'is_active']


class GroupForm(RecordForm):
    class Meta:
        model = Group
        fields = ['name', 'course', 'capacity', 'start_date', 'end_date', 'monthly_price', 'status']


class StudentForm(RecordForm):
    class Meta:
        model = Student
        fields = ['internal_code', 'full_name', 'phone', 'parent_contact', 'notes', 'status']

    def clean_internal_code(self):
        return self.cleaned_data['internal_code'].strip().upper()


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
    notes = forms.CharField(label='Ichki izoh', max_length=2000, widget=forms.Textarea, required=False)
