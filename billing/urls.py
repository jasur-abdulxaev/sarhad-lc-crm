from django.urls import path
from . import bulk, monthly, views

app_name = 'billing'
urlpatterns = [
    path('', views.index, name='index'),
    path('import/', bulk.page, name='import'),
    path('month/', monthly.page, name='month'),
    path('debtors/', views.debtors, name='debtors'),
    path('enrollments/<uuid:pk>/', views.enrollment_detail, name='enrollment'),
    path('enrollments/<uuid:enrollment_id>/terms/', views.terms_edit, name='terms'),
    path('enrollments/<uuid:enrollment_id>/terms/<uuid:pk>/', views.terms_edit, name='terms-replace'),
    path('enrollments/<uuid:enrollment_id>/freeze/', views.freeze, name='freeze'),
    path('freezes/<uuid:pk>/cancel/', views.unfreeze, name='unfreeze'),
    path('invoices/new/', views.issue, name='issue'),
    path('invoices/<uuid:pk>/', views.invoice_detail, name='invoice'),
    path('invoices/<uuid:pk>/adjust/', views.adjustment, name='adjust'),
    path('invoices/<uuid:pk>/reprice/', views.reprice, name='reprice'),
    path('payments/new/', views.payment_create, name='payment-create'),
    path('payments/<uuid:pk>/', views.payment_detail, name='payment'),
    path('payments/<uuid:pk>/allocate/', views.payment_action, {'action': 'allocate'}, name='allocate'),
    path('payments/<uuid:pk>/refund/', views.payment_action, {'action': 'refund'}, name='refund'),
]
