from django.urls import path
from . import views

app_name = 'coins'
urlpatterns = [
    path('', views.index, name='index'),
    path('groups/<uuid:pk>/', views.group, name='group'),
    path('groups/<uuid:group_id>/students/<uuid:student_id>/deduct/', views.deduct, name='deduct'),
    path('history/', views.history, name='history'),
    path('categories/new/', views.catalog_edit, {'kind': 'categories'}, name='category-new'),
    path('categories/<uuid:pk>/', views.catalog_edit, {'kind': 'categories'}, name='category-edit'),
    path('rewards/new/', views.catalog_edit, {'kind': 'rewards'}, name='reward-new'),
    path('rewards/<uuid:pk>/', views.catalog_edit, {'kind': 'rewards'}, name='reward-edit'),
    path('redeem/', views.redeem, name='redeem'),
    path('redemptions/', views.redemptions, name='redemptions'),
    path('redemptions/<uuid:pk>/cancel/', views.correction, {'action': 'cancel'}, name='cancel'),
    path('entries/<uuid:pk>/reverse/', views.correction, {'action': 'reverse'}, name='reverse'),
    path('students/<uuid:pk>/adjust/', views.correction, {'action': 'adjust'}, name='adjust'),
]
