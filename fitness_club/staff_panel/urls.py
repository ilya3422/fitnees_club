from django.urls import path
from . import views

urlpatterns = [
    path('', views.staff_dashboard, name='staff_dashboard'),
    path('clients/', views.staff_clients, name='staff_clients'),
    path('clients/<int:user_id>/', views.staff_client_detail, name='staff_client_detail'),
    path('checkin/', views.staff_checkin, name='staff_checkin'),
    path('checkin/<int:booking_id>/do/', views.staff_checkin_do, name='staff_checkin_do'),
    path('schedule/', views.staff_schedule, name='staff_schedule'),
    path('subscriptions/', views.staff_subscriptions, name='staff_subscriptions'),
    path('subscriptions/<int:subscription_id>/freeze/', views.staff_freeze_subscription, name='staff_freeze_subscription'),
    path('payments/', views.staff_payments, name='staff_payments'),
]
