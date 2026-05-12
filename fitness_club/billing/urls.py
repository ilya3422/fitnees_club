from django.urls import path
from . import views

urlpatterns = [
    path('tariffs/<int:tariff_id>/pay/', views.init_payment, name='init_payment'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('webhook/yookassa/', views.yookassa_webhook, name='yookassa_webhook'),
]
