from django.urls import path
from . import views

app_name = 'gamification'

urlpatterns = [
    path('', views.challenges, name='challenges'),
    path('<int:pk>/join/', views.challenge_join, name='challenge_join'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('achievements/', views.my_achievements, name='my_achievements'),
    path('competitions/', views.competitions, name='competitions'),
    path('competitions/<int:pk>/', views.competition_detail, name='competition_detail'),
]
