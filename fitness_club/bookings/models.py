from django.db import models


class Booking(models.Model):
    STATUS_CHOICES = [
        ('booked', 'Записан'),
        ('cancelled', 'Отменён'),
        ('attended', 'Посетил'),
        ('no_show', 'Не пришёл'),
        ('waitlisted', 'В листе ожидания'),
    ]
    SOURCE_CHOICES = [
        ('web', 'Сайт'),
        ('staff', 'Персонал'),
        ('api', 'API'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='bookings')
    session = models.ForeignKey('schedule.ClassSession', on_delete=models.CASCADE, related_name='bookings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='booked')
    booked_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    cancel_reason = models.TextField(blank=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='web')
    used_subscription = models.ForeignKey('memberships.Subscription', on_delete=models.SET_NULL, null=True, blank=True)
    notified_24h = models.BooleanField(default=False)

    class Meta:
        ordering = ['-booked_at']
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'
        unique_together = ['user', 'session']

    def __str__(self):
        return f'{self.user.email} → {self.session}'


class Attendance(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='attendances')
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, null=True, blank=True, related_name='attendance')
    session = models.ForeignKey('schedule.ClassSession', on_delete=models.CASCADE, related_name='attendances')
    checked_in_at = models.DateTimeField(auto_now_add=True)
    checked_in_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='checkins_made')
    spent_session = models.BooleanField(default=False)
    xp_earned = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-checked_in_at']
        verbose_name = 'Посещение'
        verbose_name_plural = 'Посещения'

    def __str__(self):
        return f'{self.user.email} @ {self.session}'
