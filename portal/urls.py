from django.urls import path

from . import questions, views

app_name = 'portal'
urlpatterns = [
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path('quiz/', views.quiz, name='quiz'),
    path('badges/', views.badges, name='badges'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('coins/', views.coins, name='coins'),
    path('rating/', views.rating, name='rating'),
    path('rewards/<uuid:pk>/', views.order, name='order'),
    path('rewards/<uuid:pk>/photo/', views.photo, name='photo'),
    # Staff side
    path('questions/', questions.index, name='questions'),
    path('questions/new/', questions.edit, name='question-create'),
    path('questions/decide/', questions.decide, name='question-decide'),
    path('questions/<uuid:pk>/', questions.edit, name='question-edit'),
    path('access/<uuid:pk>/', views.give_access, name='access'),
    path('orders/<uuid:pk>/deliver/', views.deliver, name='deliver'),
]
