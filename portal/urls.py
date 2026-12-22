from django.urls import path

from . import views

app_name = 'portal'
urlpatterns = [
    path('', views.shop, name='shop'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('coins/', views.coins, name='coins'),
    path('rating/', views.rating, name='rating'),
    path('rewards/<uuid:pk>/', views.order, name='order'),
    path('rewards/<uuid:pk>/photo/', views.photo, name='photo'),
    # Staff side
    path('access/<uuid:pk>/', views.give_access, name='access'),
    path('orders/<uuid:pk>/deliver/', views.deliver, name='deliver'),
]
