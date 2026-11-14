from django.urls import path
from . import views

app_name = 'academics'
urlpatterns = [
    path('teachers/', views.teachers, name='teachers'),
    path('teachers/<uuid:pk>/edit/', views.teacher_edit, name='teacher-edit'),
    path('audit/', views.audit_list, name='audit'),
    path('teaching/groups/', views.teaching_groups, name='teaching-groups'),
    path('teaching/groups/<uuid:pk>/', views.teaching_group, name='teaching-group'),
    path('teaching/students/<uuid:pk>/', views.teaching_student, name='teaching-student'),
    path('groups/<uuid:group_id>/<str:relation>/add/', views.add_relation, name='relation-add'),
    path('periods/<str:relation>/<uuid:pk>/close/', views.close_relation, name='period-close'),
    path('<str:kind>/', views.record_list, name='list'),
    path('<str:kind>/new/', views.record_edit, name='create'),
    path('<str:kind>/<uuid:pk>/', views.record_detail, name='detail'),
    path('<str:kind>/<uuid:pk>/edit/', views.record_edit, name='edit'),
    path('<str:kind>/<uuid:pk>/archive/', views.record_archive, name='archive'),
]
