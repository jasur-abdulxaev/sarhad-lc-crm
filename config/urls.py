from django.urls import include, path
from accounts import views
from portal import views as portal_views

urlpatterns = [
    path('reports/', include('reporting.urls')),
    path('coins/', include('gamification.urls')),
    path('billing/', include('billing.urls')),
    path('center/', include('academics.urls')),
    path('app/', include('portal.urls')),
    path('telegram/webhook/', portal_views.webhook, name='telegram-webhook'),
    path('health/live/', views.health_live, name='health-live'),
    path('health/ready/', views.health_ready, name='health-ready'),
    path('healthz/', views.health_live, name='healthz'),
    path('readyz/', views.deployment_ready, name='readyz'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('password/', views.change_password, name='password-change'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile-edit'),
    path('profile/photo/<uuid:user_id>/', views.profile_photo, name='profile-photo'),
    path('', views.dashboard, name='dashboard'),
    path('settings/', views.settings_hub, name='settings-hub'),
    path('staff/', views.staff_list, name='staff-list'),
    path('staff/create/', views.staff_create, name='staff-create'),
    path('staff/<uuid:user_id>/state/', views.staff_state, name='staff-state'),
    path('staff/<uuid:user_id>/reset/', views.staff_reset, name='staff-reset'),
]
