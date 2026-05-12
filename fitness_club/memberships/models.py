from django.db import models


class Tariff(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    duration_months = models.PositiveSmallIntegerField(default=1)
    sessions_per_month = models.PositiveSmallIntegerField(default=0, help_text='0 = безлимит')
    is_popular = models.BooleanField(default=False)
    freeze_days_allowed = models.PositiveSmallIntegerField(default=0)
    yookassa_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_freeze_count = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['yookassa_price']
        verbose_name = 'Тариф'
        verbose_name_plural = 'Тарифы'

    def __str__(self):
        return self.name


class Subscription(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='subscriptions')
    tariff = models.ForeignKey(Tariff, on_delete=models.CASCADE, related_name='subscriptions')
    start_date = models.DateField()
    end_date = models.DateField()
    sessions_used = models.PositiveIntegerField(default=0)
    sessions_total = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    qr_code = models.CharField(max_length=50, blank=True, unique=True)
    auto_renew = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'

    def __str__(self):
        return f'{self.user.email} — {self.tariff.name}'


class SubscriptionFreeze(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активна'),
        ('completed', 'Завершена'),
        ('cancelled', 'Отменена'),
    ]
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='freezes')
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заморозка'
        verbose_name_plural = 'Заморозки'
