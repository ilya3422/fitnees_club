from django.contrib import admin
from .models import (
    BodyMetrics, FitnessGoal, WorkoutLog, MeasurementHistory,
    Exercise, ExerciseLog, ExerciseMedia, FoodLog, GoalProgress, MealPlanDay,
    MuscleGroup, PlanProgress, TrainerMealPlan, UserGoal, UserWorkoutPlan,
    WorkoutDiary, WorkoutPlan, WorkoutPlanDay, PlanExercise
)


@admin.register(BodyMetrics)
class BodyMetricsAdmin(admin.ModelAdmin):
    list_display = ('user', 'height_cm', 'weight_kg', 'body_fat_percent', 'measured_at')
    list_filter = ('measured_at',)
    date_hierarchy = 'measured_at'


@admin.register(WorkoutLog)
class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'workout_type', 'title', 'duration_minutes', 'performed_at')
    list_filter = ('workout_type',)
    date_hierarchy = 'performed_at'


@admin.register(FitnessGoal)
class FitnessGoalAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'target_date', 'status', 'created_at')
    list_filter = ('status',)
    date_hierarchy = 'created_at'


@admin.register(MeasurementHistory)
class MeasurementHistoryAdmin(admin.ModelAdmin):
    list_display = ('metric', 'field_name', 'old_value', 'new_value', 'changed_at')
    list_filter = ('field_name',)


@admin.register(MuscleGroup)
class MuscleGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('name', 'difficulty', 'is_active', 'created_at')
    list_filter = ('difficulty', 'is_active', 'muscle_groups')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('muscle_groups',)


@admin.register(ExerciseMedia)
class ExerciseMediaAdmin(admin.ModelAdmin):
    list_display = ('exercise', 'media_type', 'title', 'order', 'is_active')
    list_filter = ('media_type', 'is_active')


@admin.register(WorkoutPlan)
class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_public', 'is_active', 'created_by', 'created_at')
    list_filter = ('is_public', 'is_active')


class PlanExerciseInline(admin.TabularInline):
    model = PlanExercise
    extra = 1


@admin.register(WorkoutPlanDay)
class WorkoutPlanDayAdmin(admin.ModelAdmin):
    list_display = ('plan', 'day_number', 'name')
    list_filter = ('plan',)
    inlines = [PlanExerciseInline]


@admin.register(UserWorkoutPlan)
class UserWorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'start_date', 'end_date', 'assigned_by')
    list_filter = ('status', 'start_date')


@admin.register(PlanProgress)
class PlanProgressAdmin(admin.ModelAdmin):
    list_display = ('user_plan', 'day', 'is_completed', 'completed_at')
    list_filter = ('is_completed',)


@admin.register(ExerciseLog)
class ExerciseLogAdmin(admin.ModelAdmin):
    list_display = ('workout_log', 'exercise', 'sets', 'reps', 'weight_kg')
    list_filter = ('exercise',)


@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'meal_type', 'title', 'calories', 'eaten_at')
    list_filter = ('meal_type', 'eaten_at')
    date_hierarchy = 'eaten_at'


@admin.register(UserGoal)
class UserGoalAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'current_value', 'target_value', 'unit', 'is_active')
    list_filter = ('is_active',)


@admin.register(GoalProgress)
class GoalProgressAdmin(admin.ModelAdmin):
    list_display = ('goal', 'value', 'created_at')
    date_hierarchy = 'created_at'


@admin.register(WorkoutDiary)
class WorkoutDiaryAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'mood', 'created_at')
    date_hierarchy = 'created_at'


class MealPlanDayInline(admin.TabularInline):
    model = MealPlanDay
    extra = 1


@admin.register(TrainerMealPlan)
class TrainerMealPlanAdmin(admin.ModelAdmin):
    list_display = ('user', 'trainer', 'title', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active', 'start_date')
    inlines = [MealPlanDayInline]
