from django.contrib import admin
from .models import SocialPost, Comment, Reaction, InterestGroup, GroupPost, Follow


@admin.register(SocialPost)
class SocialPostAdmin(admin.ModelAdmin):
    list_display = ['author', 'content_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['author__email', 'content']

    def content_preview(self, obj):
        return obj.content[:60]
    content_preview.short_description = 'Контент'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'content_preview', 'created_at']
    search_fields = ['author__email', 'content']

    def content_preview(self, obj):
        return obj.content[:60]
    content_preview.short_description = 'Контент'


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'type', 'created_at']


@admin.register(InterestGroup)
class InterestGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    filter_horizontal = ['members']


@admin.register(GroupPost)
class GroupPostAdmin(admin.ModelAdmin):
    list_display = ['author', 'group', 'created_at']


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'following', 'created_at']
