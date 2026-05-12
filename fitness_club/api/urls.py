from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

app_name = 'api'

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', views.ProfileView.as_view(), name='api_profile'),
    path('trainers/', views.TrainerListView.as_view(), name='api_trainers'),
    path('workouts/', views.WorkoutLogListCreateView.as_view(), name='api_workouts'),
    path('goals/', views.FitnessGoalListCreateView.as_view(), name='api_goals'),
    path('achievements/', views.AchievementListView.as_view(), name='api_achievements'),
    path('leaderboard/', views.LeaderboardView.as_view(), name='api_leaderboard'),
    path('sessions/', views.ClassSessionListView.as_view(), name='api_sessions'),
]
