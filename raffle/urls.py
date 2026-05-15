from django.urls import path
from . import views

urlpatterns = [
    path('', views.raffle_view, name='raffle'),
    path('multi/', views.multi_raffle_view, name='multi_raffle'),
    path('history/', views.raffle_history_view, name='raffle_history'),
]