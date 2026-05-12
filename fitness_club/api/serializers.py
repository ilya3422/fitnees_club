from rest_framework import serializers
from accounts.models import User
from club.models import Trainer
from schedule.models import ClassSession
from fitness.models import WorkoutLog, FitnessGoal
from gamification.models import UserAchievement, LeaderboardEntry


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'is_staff']


class TrainerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trainer
        fields = ['id', 'first_name', 'last_name', 'slug', 'specialization', 'is_active']


class WorkoutLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkoutLog
        fields = ['id', 'date', 'workout_type', 'title', 'duration', 'calories']


class FitnessGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = FitnessGoal
        fields = ['id', 'title', 'description', 'target_date', 'status']


class AchievementSerializer(serializers.ModelSerializer):
    achievement_name = serializers.CharField(source='achievement.name', read_only=True)
    xp_reward = serializers.IntegerField(source='achievement.xp_reward', read_only=True)

    class Meta:
        model = UserAchievement
        fields = ['id', 'achievement_name', 'xp_reward', 'earned_at']


class LeaderboardSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)

    class Meta:
        model = LeaderboardEntry
        fields = ['id', 'user_name', 'score']


class ClassSessionSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='template.title', read_only=True)
    trainer_name = serializers.CharField(source='trainer.full_name', read_only=True)

    class Meta:
        model = ClassSession
        fields = ['id', 'title', 'date', 'start_at', 'end_at', 'room', 'trainer_name', 'capacity', 'is_active']
