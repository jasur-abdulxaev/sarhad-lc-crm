from django.urls import path
from . import teacher_pay, views

app_name = 'reports'
urlpatterns = [
    path('', views.index, name='index'), path('export.csv', views.export, name='export'),
    path('snapshots/', views.save_snapshot, name='snapshot'), path('payroll/sync/', views.sync, name='sync'),
    path('agreements/', views.agreements, name='agreements'), path('rate/<uuid:pk>/', views.rate, name='rate'),
    path('agreements/new/', views.agreement_create, name='agreement-new'),
    path('agreements/<uuid:pk>/close/', views.agreement_close, name='agreement-close'),
    path('cash/', views.cash_history, name='cash'), path('cash/new/', views.cash_create, name='cash-new'),
    path('cash/<uuid:pk>/reverse/', views.cash_reverse, name='cash-reverse'),
    path('payroll/correct/', views.payroll_correct, name='correct'), path('payroll/', views.payroll_history, name='payroll'),
    path('mine/', teacher_pay.page, name='mine'),
]
