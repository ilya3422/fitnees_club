from django.db import models


class Achievement(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Emoji или CSS-класс')
    xp_reward = models.PositiveIntegerField(default=0)
    trigger_event = models.CharField(max_length=50, blank=True, help_text='Код события, например: first_visit')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Достижение'
        verbose_name_plural = 'Достижения'

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name='users')
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'achievement')
        ordering = ['-earned_at']
        verbose_name = 'Достижение пользователя'
        verbose_name_plural = 'Достижения пользователей'


class XPTransaction(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='xp_transactions')
    amount = models.IntegerField()
    reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'XP транзакция'
        verbose_name_plural = 'XP транзакции'


class UserLevel(models.Model):
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='level')
    level = models.PositiveIntegerField(default=1)
    total_xp = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Уровень пользователя'
        verbose_name_plural = 'Уровни пользователей'


class LeaderboardEntry(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='leaderboard_entries')
    score = models.PositiveIntegerField(default=0)
    period = models.CharField(max_length=20, default='all_time', choices=[('week', 'Неделя'), ('month', 'Месяц'), ('all_time', 'Всё время')])
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'period')
        ordering = ['-score']
        verbose_name = 'Запись таблицы лидеров'
        verbose_name_plural = 'Таблица лидеров'


class Challenge(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    goal_type = models.CharField(max_length=50, choices=[('workouts', 'Тренировки'), ('steps', 'Шаги'), ('distance', 'Дистанция'), ('calories', 'Калории')])
    goal_value = models.PositiveIntegerField()
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    xp_reward = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Челлендж'
        verbose_name_plural = 'Челленджи'

    def __str__(self):
        return self.title


class ChallengeParticipant(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='challenge_participations')
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='participants')
    progress = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'challenge')
        ordering = ['-joined_at']
        verbose_name = 'Участник челленджа'
        verbose_name_plural = 'Участники челленджей'


class Competition(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rules = models.TextField(blank=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Соревнование'
        verbose_name_plural = 'Соревнования'

    def __str__(self):
        return self.name


class CompetitionResult(models.Model):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='results')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='competition_results')
    score = models.PositiveIntegerField(default=0)
    rank = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('competition', 'user')
        ordering = ['-score']
        verbose_name = 'Результат соревнования'
        verbose_name_plural = 'Результаты соревнований'
