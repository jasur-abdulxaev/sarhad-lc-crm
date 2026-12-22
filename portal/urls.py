from django.urls import path

from . import contest_views, leads, play_views, questions, views

app_name = 'portal'
urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path('quiz/', views.quiz, name='quiz'),
    path('join/', play_views.join, name='join'),
    path('enter/', play_views.enter, name='enter'),
    path('practice/', play_views.practice_home, name='practice'),
    path('practice/<uuid:pk>/<str:kind>/', play_views.begin, name='begin'),
    path('round/<uuid:pk>/', play_views.round_page, name='round'),
    path('trial/<uuid:pk>/', play_views.trial, name='trial'),
    path('sarhad/', play_views.premium, name='premium'),
    path('contest/<uuid:pk>/', contest_views.play, name='contest'),
    path('badges/', views.badges, name='badges'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('coins/', views.coins, name='coins'),
    path('rating/', views.rating, name='rating'),
    path('league/', views.league, name='league'),
    path('profile/', views.profile, name='profile'),
    path('streak/', views.streak, name='streak'),
    path('reminders/', views.reminders, name='reminders'),
    path('feedback/', views.feedback, name='feedback'),
    path('rewards/<uuid:pk>/', views.order, name='order'),
    path('rewards/<uuid:pk>/photo/', views.photo, name='photo'),
    # Staff side
    path('leads/', leads.index, name='leads'),
    path('leads/<uuid:pk>/', leads.decide, name='lead-decide'),
    path('leads/player/<uuid:pk>/', leads.hide, name='player-hide'),
    path('levels/', leads.guides, name='guides'),
    path('messages/', views.feedback_list, name='messages'),
    path('contests/', contest_views.manage, name='contests'),
    path('contests/<uuid:pk>/<str:action>/', contest_views.decide, name='contest-decide'),
    path('questions/', questions.index, name='questions'),
    path('questions/new/', questions.edit, name='question-create'),
    path('questions/decide/', questions.decide, name='question-decide'),
    path('questions/<uuid:pk>/', questions.edit, name='question-edit'),
    path('access/<uuid:pk>/', views.give_access, name='access'),
    path('orders/<uuid:pk>/deliver/', views.deliver, name='deliver'),
]
