from django.db import models


class Notification(models.Model):
    TYPE_CHOICES = [
        ('booking_reminder', 'Напоминание о занятии'),
        ('subscription_expiring', 'Окончание абонемента'),
        ('achievement', 'Новое достижение'),
        ('payment', 'Платёж'),
        ('message', 'Сообщение'),
        ('checkin', 'Check-in'),
        ('goal', 'Цель достигнута'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES, default='payment')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_object_id = models.PositiveIntegerField(blank=True, null=True)
    related_content_type = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'

    def __str__(self):
        return f'{self.user.email}: {self.title}'


class NotificationPreference(models.Model):
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='notification_preference')
    email_enabled = models.BooleanField(default=True)
    push_enabled = models.BooleanField(default=False)
    booking_reminders = models.BooleanField(default=True)
    subscription_expiring = models.BooleanField(default=True)
    marketing = models.BooleanField(default=False)
    messages = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Настройки уведомлений'
        verbose_name_plural = 'Настройки уведомлений'

    def __str__(self):
        return f'Настройки {self.user.email}'
