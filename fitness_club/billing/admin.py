from django.contrib import admin
from .models import Payment, Refund, PromoCode, PromoCodeUsage, GiftCertificate, LoyaltyPoint


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'subscription', 'amount', 'status', 'yookassa_payment_id', 'created_at')
    list_filter = ('status',)
    date_hierarchy = 'created_at'


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ('user', 'payment', 'amount', 'status', 'created_at')
    list_filter = ('status',)


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'discount_amount', 'used_count', 'max_uses', 'valid_until', 'is_active')
    list_filter = ('is_active',)


@admin.register(PromoCodeUsage)
class PromoCodeUsageAdmin(admin.ModelAdmin):
    list_display = ('promo_code', 'user', 'payment', 'discount_applied', 'created_at')


@admin.register(GiftCertificate)
class GiftCertificateAdmin(admin.ModelAdmin):
    list_display = ('code', 'amount', 'status', 'valid_until', 'created_at')
    list_filter = ('status',)


@admin.register(LoyaltyPoint)
class LoyaltyPointAdmin(admin.ModelAdmin):
    list_display = ('user', 'points', 'reason', 'created_at')
    list_filter = ('reason',)
