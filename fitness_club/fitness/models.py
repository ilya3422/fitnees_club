from django.db import models


class BodyMetrics(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='body_metrics')
    height_cm = models.PositiveSmallIntegerField(blank=True, null=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    body_fat_percent = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    muscle_mass_kg = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    chest_cm = models.PositiveSmallIntegerField(blank=True, null=True)
    waist_cm = models.PositiveSmallIntegerField(blank=True, null=True)
    hips_cm = models.PositiveSmallIntegerField(blank=True, null=True)
    measured_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-measured_at']
        verbose_name = 'Антропометрия'
        verbose_name_plural = 'Антропометрия'

    def __str__(self):
        return f'Замер {self.user.email} от {self.measured_at}'


class WorkoutLog(models.Model):
    TYPE_CHOICES = [
        ('strength', 'Силовая'),
        ('cardio', 'Кардио'),
        ('stretching', 'Растяжка'),
        ('group', 'Групповая'),
        ('personal', 'Персональная'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='workout_logs')
    workout_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200, blank=True)
    duration_minutes = models.PositiveSmallIntegerField(default=60)
    calories_burned = models.PositiveIntegerField(blank=True, null=True)
    notes = models.TextField(blank=True)
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-performed_at']
        verbose_name = 'Тренировка'
        verbose_name_plural = 'Тренировки'

    def __str__(self):
        return f'{self.user.email} — {self.get_workout_type_display()}'


class FitnessGoal(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активная'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='fitness_goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Цель'
        verbose_name_plural = 'Цели'

    def __str__(self):
        return self.title


class MeasurementHistory(models.Model):
    metric = models.ForeignKey(BodyMetrics, on_delete=models.CASCADE, related_name='history')
    field_name = models.CharField(max_length=50)
    old_value = models.CharField(max_length=20)
    new_value = models.CharField(max_length=20)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']
        verbose_name = 'История изменений'
        verbose_name_plural = 'История изменений'


class MuscleGroup(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Группа мышц'
        verbose_name_plural = 'Группы мышц'

    def __str__(self):
        return self.name


class Exercise(models.Model):
    DIFFICULTY_CHOICES = [
        ('beginner', 'Начинающий'),
        ('intermediate', 'Средний'),
        ('advanced', 'Продвинутый'),
    ]
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    muscle_groups = models.ManyToManyField(MuscleGroup, related_name='exercises', blank=True)
    description = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='intermediate')
    equipment = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Упражнение'
        verbose_name_plural = 'Упражнения'

    def __str__(self):
        return self.name


class ExerciseMedia(models.Model):
    MEDIA_CHOICES = [
        ('image', 'Изображение'),
        ('video', 'Видео'),
    ]
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='media')
    media_type = models.CharField(max_length=20, choices=MEDIA_CHOICES, default='image')
    title = models.CharField(max_length=200, blank=True)
    url = models.URLField(blank=True)
    file = models.FileField(upload_to='exercise_media/', blank=True)
    order = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Медиа упражнения'
        verbose_name_plural = 'Медиа упражнений'

    def __str__(self):
        return self.title or f'{self.exercise.name} — {self.get_media_type_display()}'


class WorkoutPlan(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='created_plans', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'План тренировки'
        verbose_name_plural = 'Планы тренировок'

    def __str__(self):
        return self.name


class WorkoutPlanDay(models.Model):
    plan = models.ForeignKey(WorkoutPlan, on_delete=models.CASCADE, related_name='days')
    day_number = models.PositiveSmallIntegerField()
    name = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['day_number']
        unique_together = ['plan', 'day_number']
        verbose_name = 'День плана'
        verbose_name_plural = 'Дни плана'

    def __str__(self):
        return f'{self.plan.name} — День {self.day_number}'


class PlanExercise(models.Model):
    day = models.ForeignKey(WorkoutPlanDay, on_delete=models.CASCADE, related_name='exercises')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='plan_uses')
    sets = models.PositiveSmallIntegerField(default=3)
    reps = models.CharField(max_length=20, blank=True, help_text='Например: 10-12')
    rest_seconds = models.PositiveSmallIntegerField(default=60)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['order']
        verbose_name = 'Упражнение в плане'
        verbose_name_plural = 'Упражнения в планах'


class UserWorkoutPlan(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активен'),
        ('completed', 'Завершён'),
        ('paused', 'Пауза'),
        ('cancelled', 'Отменён'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='user_workout_plans')
    plan = models.ForeignKey(WorkoutPlan, on_delete=models.CASCADE, related_name='assigned_users')
    assigned_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_workout_plans')
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'План пользователя'
        verbose_name_plural = 'Планы пользователей'

    def __str__(self):
        return f'{self.user.email} — {self.plan.name}'


class PlanProgress(models.Model):
    user_plan = models.ForeignKey(UserWorkoutPlan, on_delete=models.CASCADE, related_name='progress_entries')
    day = models.ForeignKey(WorkoutPlanDay, on_delete=models.CASCADE, related_name='progress_entries')
    completed_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user_plan', 'day')
        ordering = ['day__day_number']
        verbose_name = 'Прогресс плана'
        verbose_name_plural = 'Прогресс планов'


class ExerciseLog(models.Model):
    workout_log = models.ForeignKey(WorkoutLog, on_delete=models.CASCADE, related_name='exercise_logs')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='logs')
    sets = models.PositiveSmallIntegerField(default=1)
    reps = models.PositiveSmallIntegerField(blank=True, null=True)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    duration_seconds = models.PositiveIntegerField(blank=True, null=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Лог упражнения'
        verbose_name_plural = 'Логи упражнений'


class FoodLog(models.Model):
    MEAL_CHOICES = [
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед'),
        ('dinner', 'Ужин'),
        ('snack', 'Перекус'),
    ]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='food_logs')
    meal_type = models.CharField(max_length=20, choices=MEAL_CHOICES)
    title = models.CharField(max_length=200)
    calories = models.PositiveIntegerField(default=0)
    protein_g = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    fat_g = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    carbs_g = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    eaten_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-eaten_at']
        verbose_name = 'Запись питания'
        verbose_name_plural = 'Дневник питания'

    def __str__(self):
        return f'{self.user.email} — {self.title}'


class UserGoal(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='user_goals')
    title = models.CharField(max_length=200)
    target_value = models.DecimalField(max_digits=10, decimal_places=2)
    current_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=30, blank=True)
    deadline = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Цель пользователя'
        verbose_name_plural = 'Цели пользователей'


class GoalProgress(models.Model):
    goal = models.ForeignKey(UserGoal, on_delete=models.CASCADE, related_name='progress_entries')
    value = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Прогресс цели'
        verbose_name_plural = 'Прогресс целей'


class WorkoutDiary(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='workout_diary_entries')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    mood = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Дневник тренировки'
        verbose_name_plural = 'Дневник тренировок'


class TrainerMealPlan(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='meal_plans')
    trainer = models.ForeignKey('club.Trainer', on_delete=models.SET_NULL, null=True, blank=True, related_name='meal_plans')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'План питания'
        verbose_name_plural = 'Планы питания'

    def __str__(self):
        return f'{self.user.email} — {self.title}'


class MealPlanDay(models.Model):
    meal_plan = models.ForeignKey(TrainerMealPlan, on_delete=models.CASCADE, related_name='days')
    day_number = models.PositiveSmallIntegerField()
    breakfast = models.TextField(blank=True)
    lunch = models.TextField(blank=True)
    dinner = models.TextField(blank=True)
    snacks = models.TextField(blank=True)
    calories_target = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('meal_plan', 'day_number')
        ordering = ['day_number']
        verbose_name = 'День плана питания'
        verbose_name_plural = 'Дни планов питания'
