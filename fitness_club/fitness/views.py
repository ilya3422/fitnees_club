from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import BodyMetrics, FitnessGoal, FoodLog, TrainerMealPlan, UserWorkoutPlan, WorkoutLog


@login_required
def workouts(request):
    logs = WorkoutLog.objects.filter(user=request.user).order_by('-performed_at')[:50]
    return render(request, 'fitness/workouts.html', {'workouts': logs})


@login_required
def my_workout_plans(request):
    plans = UserWorkoutPlan.objects.filter(user=request.user).select_related('plan', 'assigned_by').prefetch_related('progress_entries')
    return render(request, 'fitness/my_workout_plans.html', {'plans': plans})


@login_required
def complete_plan_day(request, plan_id, day_id):
    user_plan = get_object_or_404(UserWorkoutPlan, id=plan_id, user=request.user)
    progress, created = user_plan.progress_entries.get_or_create(day_id=day_id)
    progress.is_completed = True
    progress.completed_at = timezone.now()
    progress.save(update_fields=['is_completed', 'completed_at'])
    messages.success(request, 'День плана отмечен выполненным.')
    return redirect('my_workout_plans')


@login_required
def nutrition(request):
    logs = FoodLog.objects.filter(user=request.user)[:50]
    meal_plans = TrainerMealPlan.objects.filter(user=request.user, is_active=True).prefetch_related('days')[:5]
    return render(request, 'fitness/nutrition.html', {'logs': logs, 'meal_plans': meal_plans})


@login_required
def add_food_log(request):
    if request.method == 'POST':
        FoodLog.objects.create(
            user=request.user,
            meal_type=request.POST.get('meal_type', 'breakfast'),
            title=request.POST.get('title', ''),
            calories=int(request.POST.get('calories') or 0),
            protein_g=request.POST.get('protein_g') or 0,
            fat_g=request.POST.get('fat_g') or 0,
            carbs_g=request.POST.get('carbs_g') or 0,
        )
        messages.success(request, 'Запись питания добавлена.')
        return redirect('nutrition')
    return render(request, 'fitness/add_food_log.html')


@login_required
def add_workout(request):
    if request.method == 'POST':
        log = WorkoutLog.objects.create(
            user=request.user,
            workout_type=request.POST.get('workout_type', 'strength'),
            title=request.POST.get('title', ''),
            duration_minutes=int(request.POST.get('duration_minutes', 60)),
            calories_burned=request.POST.get('calories_burned') or None,
            notes=request.POST.get('notes', ''),
        )
        messages.success(request, 'Тренировка добавлена!')
        return redirect('workouts')
    return render(request, 'fitness/add_workout.html')


@login_required
def goals(request):
    goals_list = FitnessGoal.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'fitness/goals.html', {'goals': goals_list})


@login_required
def add_goal(request):
    if request.method == 'POST':
        FitnessGoal.objects.create(
            user=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            target_date=request.POST.get('target_date') or None,
        )
        messages.success(request, 'Цель добавлена!')
        return redirect('goals')
    return render(request, 'fitness/add_goal.html')


@login_required
def measurements(request):
    metrics = BodyMetrics.objects.filter(user=request.user).order_by('-measured_at')[:20]
    latest = metrics.first()
    return render(request, 'fitness/measurements.html', {
        'metrics': metrics,
        'latest': latest,
    })


@login_required
def add_measurement(request):
    if request.method == 'POST':
        BodyMetrics.objects.create(
            user=request.user,
            height_cm=request.POST.get('height_cm') or None,
            weight_kg=request.POST.get('weight_kg') or None,
            body_fat_percent=request.POST.get('body_fat_percent') or None,
            muscle_mass_kg=request.POST.get('muscle_mass_kg') or None,
            chest_cm=request.POST.get('chest_cm') or None,
            waist_cm=request.POST.get('waist_cm') or None,
            hips_cm=request.POST.get('hips_cm') or None,
        )
        messages.success(request, 'Замеры сохранены!')
        return redirect('measurements')
    return render(request, 'fitness/add_measurement.html')


def exercises(request):
    from .models import Exercise
    exercises_list = Exercise.objects.filter(is_active=True).select_related()
    return render(request, 'fitness/exercises.html', {'exercises': exercises_list})


def exercise_detail(request, slug):
    from .models import Exercise
    exercise = get_object_or_404(Exercise, slug=slug, is_active=True)
    return render(request, 'fitness/exercise_detail.html', {'exercise': exercise})


def workout_plans(request):
    from .models import WorkoutPlan
    plans = WorkoutPlan.objects.filter(is_active=True, is_public=True)
    return render(request, 'fitness/workout_plans.html', {'plans': plans})


def workout_plan_detail(request, pk):
    from .models import WorkoutPlan
    plan = get_object_or_404(WorkoutPlan, pk=pk, is_active=True)
    return render(request, 'fitness/workout_plan_detail.html', {'plan': plan})


def bmi(request):
    result = None
    if request.method == 'POST':
        try:
            height = float(request.POST.get('height', 0)) / 100
            weight = float(request.POST.get('weight', 0))
            if height > 0:
                bmi_val = round(weight / (height ** 2), 1)
                if bmi_val < 18.5:
                    category = 'Недостаточный вес'
                elif bmi_val < 25:
                    category = 'Норма'
                elif bmi_val < 30:
                    category = 'Избыточный вес'
                else:
                    category = 'Ожирение'
                result = {'bmi': bmi_val, 'category': category}
        except ValueError:
            pass
    return render(request, 'fitness/bmi.html', {'result': result})


def calories(request):
    result = None
    if request.method == 'POST':
        try:
            weight = float(request.POST.get('weight', 0))
            height = float(request.POST.get('height', 0))
            age = int(request.POST.get('age', 0))
            gender = request.POST.get('gender', 'male')
            activity = float(request.POST.get('activity', 1.2))
            if gender == 'male':
                bmr = 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
            else:
                bmr = 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)
            result = round(bmr * activity)
        except ValueError:
            pass
    return render(request, 'fitness/calories.html', {'result': result})


def water(request):
    result = None
    if request.method == 'POST':
        try:
            weight = float(request.POST.get('weight', 0))
            activity = float(request.POST.get('activity', 0))
            result = round((weight * 35) + (activity * 500))
        except ValueError:
            pass
    return render(request, 'fitness/water.html', {'result': result})
