from django.db import models


class ClassTemplate(models.Model):
    WEEKDAY_CHOICES = [(i, day) for i, day in enumerate(['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'])]
    title = models.CharField(max_length=200)
    trainer = models.ForeignKey('club.Trainer', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_templates')
    room = models.ForeignKey('club.Room', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_templates')
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField()
    duration_minutes = models.PositiveSmallIntegerField(default=60)
    difficulty = models.CharField(max_length=50, blank=True)
    capacity = models.PositiveSmallIntegerField(default=20)
    color_tag = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['weekday', 'start_time']
        verbose_name = 'Шаблон занятия'
        verbose_name_plural = 'Шаблоны занятий'

    def __str__(self):
        return f'{self.title} ({self.get_weekday_display()} {self.start_time.strftime("%H:%M")})'


class ClassSession(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Запланировано'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]
    template = models.ForeignKey(ClassTemplate, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    date = models.DateField()
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    trainer = models.ForeignKey('club.Trainer', on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    room = models.ForeignKey('club.Room', on_delete=models.SET_NULL, null=True, blank=True, related_name='sessions')
    capacity = models.PositiveSmallIntegerField(default=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date', '-start_at']
        verbose_name = 'Занятие'
        verbose_name_plural = 'Занятия'

    def __str__(self):
        return f'{self.start_at.strftime("%d.%m %H:%M")} — {self.trainer}' if self.trainer else str(self.start_at)

    @property
    def booked_count(self):
        return self.bookings.filter(status='booked').count()

    @property
    def available_spots(self):
        return max(0, self.capacity - self.booked_count)
