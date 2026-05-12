from django.db import models
from django.utils import timezone


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('succeeded', 'Успешно'),
        ('cancelled', 'Отменён'),
        ('refunded', 'Возвращён'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='payments')
    subscription = models.ForeignKey('memberships.Subscription', on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    yookassa_payment_id = models.CharField(max_length=100, blank=True)
    yookassa_confirmation_url = models.URLField(blank=True)
    idempotence_key = models.CharField(max_length=100, blank=True, db_index=True)
    payment_method = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Платёж'
        verbose_name_plural = 'Платежи'

    def __str__(self):
        return f'{self.user.email} — {self.amount}₽ ({self.status})'


class Refund(models.Model):
    STATUS_CHOICES = [
        ('requested', 'Запрошен'),
        ('approved', 'Одобрен'),
        ('rejected', 'Отклонён'),
        ('processed', 'Обработан'),
    ]
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    reason = models.TextField(blank=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    processed_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_refunds')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Возврат'
        verbose_name_plural = 'Возвраты'


class PromoCode(models.Model):
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    discount_percent = models.PositiveSmallIntegerField(default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_uses = models.PositiveIntegerField(default=0, help_text='0 = безлимит')
    used_count = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды'

    def __str__(self):
        return self.code

    def is_valid(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if now < self.valid_from:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        if self.max_uses > 0 and self.used_count >= self.max_uses:
            return False
        return True


class PromoCodeUsage(models.Model):
    promo_code = models.ForeignKey(PromoCode, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='promo_usages')
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='promo_usages')
    discount_applied = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('promo_code', 'user')
        verbose_name = 'Использование промокода'
        verbose_name_plural = 'Использования промокодов'


class GiftCertificate(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активен'),
        ('used', 'Использован'),
        ('expired', 'Истёк'),
    ]
    code = models.CharField(max_length=20, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchaser = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='purchased_certificates')
    recipient_email = models.EmailField(blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    valid_until = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Подарочный сертификат'
        verbose_name_plural = 'Подарочные сертификаты'

    def __str__(self):
        return f'Сертификат {self.code}'


class LoyaltyPoint(models.Model):
    REASON_CHOICES = [
        ('purchase', 'Покупка'),
        ('referral', 'Реферал'),
        ('bonus', 'Бонус'),
        ('manual', 'Вручную'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='loyalty_points')
    points = models.IntegerField(default=0)
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Балл лояльности'
        verbose_name_plural = 'Баллы лояльности'
