from django.contrib import admin
from .models import (
    Achievement, Challenge, ChallengeParticipant, Competition, CompetitionResult,
    LeaderboardEntry, UserAchievement, UserLevel, XPTransaction
)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('name', 'xp_reward', 'trigger_event', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'trigger_event')


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ('user', 'achievement', 'earned_at')
    list_filter = ('earned_at',)


@admin.register(XPTransaction)
class XPTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'reason', 'created_at')
    list_filter = ('created_at',)


@admin.register(UserLevel)
class UserLevelAdmin(admin.ModelAdmin):
    list_display = ('user', 'level', 'total_xp', 'updated_at')
    list_filter = ('level',)


@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'period', 'updated_at')
    list_filter = ('period',)


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'goal_type', 'goal_value', 'start_at', 'end_at', 'is_active')
    list_filter = ('goal_type', 'is_active')


@admin.register(ChallengeParticipant)
class ChallengeParticipantAdmin(admin.ModelAdmin):
    list_display = ('user', 'challenge', 'progress', 'completed', 'joined_at')
    list_filter = ('completed', 'challenge')


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_at', 'end_at', 'is_active', 'created_at')
    list_filter = ('is_active',)


@admin.register(CompetitionResult)
class CompetitionResultAdmin(admin.ModelAdmin):
    list_display = ('competition', 'user', 'score', 'rank', 'created_at')
    list_filter = ('competition',)
