from django.contrib import admin
from .models import Tariff, Subscription, SubscriptionFreeze


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_months', 'sessions_per_month', 'yookassa_price', 'is_popular', 'is_active')
    list_filter = ('is_popular', 'is_active')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'tariff', 'start_date', 'end_date', 'sessions_used', 'sessions_total', 'is_active')
    list_filter = ('is_active',)
    date_hierarchy = 'start_date'


@admin.register(SubscriptionFreeze)
class SubscriptionFreezeAdmin(admin.ModelAdmin):
    list_display = ('subscription', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status',)
