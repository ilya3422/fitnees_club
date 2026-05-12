from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('trainers/', views.trainers, name='trainers'),
    path('schedule/', views.schedule, name='schedule'),
    path('tariffs/', views.tariffs, name='tariffs'),
    path('contact/', views.contact, name='contact'),
    path('faq/', views.faq, name='faq'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('trainers/<slug>/', views.trainer_detail, name='trainer_detail'),
    path('book/<int:session_id>/', views.book_session, name='book_session'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('tariffs/<int:tariff_id>/buy/', views.buy_tariff, name='buy_tariff'),
    path('services/', views.services, name='services'),
    path('referral/', views.referral, name='referral'),
    path('trainers/<slug>/pt/', views.pt_booking, name='pt_booking'),
    path('push-subscription/', views.save_push_subscription, name='save_push_subscription'),
    path('notifications/settings/', views.notification_settings, name='notification_settings'),
]
