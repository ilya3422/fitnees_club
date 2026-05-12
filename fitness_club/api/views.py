from rest_framework import generics, permissions
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.models import User
from club.models import Trainer
from schedule.models import ClassSession
from fitness.models import WorkoutLog, FitnessGoal
from gamification.models import UserAchievement, LeaderboardEntry
from .serializers import (
    UserSerializer, TrainerSerializer, WorkoutLogSerializer,
    FitnessGoalSerializer, AchievementSerializer, LeaderboardSerializer,
    ClassSessionSerializer
)


class ProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class TrainerListView(generics.ListAPIView):
    queryset = Trainer.objects.filter(is_active=True)
    serializer_class = TrainerSerializer
    permission_classes = [permissions.AllowAny]


class WorkoutLogListCreateView(generics.ListCreateAPIView):
    serializer_class = WorkoutLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WorkoutLog.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FitnessGoalListCreateView(generics.ListCreateAPIView):
    serializer_class = FitnessGoalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return FitnessGoal.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AchievementListView(generics.ListAPIView):
    serializer_class = AchievementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user)


class LeaderboardView(generics.ListAPIView):
    queryset = LeaderboardEntry.objects.filter(period='all_time').select_related('user')[:50]
    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.AllowAny]


class ClassSessionListView(generics.ListAPIView):
    queryset = ClassSession.objects.filter(is_active=True)
    serializer_class = ClassSessionSerializer
    permission_classes = [permissions.AllowAny]
