from django.urls import path
from . import views

urlpatterns = [
    path('workouts/', views.workouts, name='workouts'),
    path('workouts/add/', views.add_workout, name='add_workout'),
    path('my-plans/', views.my_workout_plans, name='my_workout_plans'),
    path('my-plans/<int:plan_id>/days/<int:day_id>/complete/', views.complete_plan_day, name='complete_plan_day'),
    path('nutrition/', views.nutrition, name='nutrition'),
    path('nutrition/add/', views.add_food_log, name='add_food_log'),
    path('goals/', views.goals, name='goals'),
    path('goals/add/', views.add_goal, name='add_goal'),
    path('measurements/', views.measurements, name='measurements'),
    path('measurements/add/', views.add_measurement, name='add_measurement'),
    path('exercises/', views.exercises, name='exercises'),
    path('exercises/<slug>/', views.exercise_detail, name='exercise_detail'),
    path('workout-plans/', views.workout_plans, name='workout_plans'),
    path('workout-plans/<int:pk>/', views.workout_plan_detail, name='workout_plan_detail'),
    path('bmi/', views.bmi, name='bmi'),
    path('calories/', views.calories, name='calories'),
    path('water/', views.water, name='water'),
]
