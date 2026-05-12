from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at']
    filter_horizontal = ['participants']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'conversation', 'text_preview', 'is_read', 'created_at']
    search_fields = ['sender__email', 'text']

    def text_preview(self, obj):
        return obj.text[:60]
    text_preview.short_description = 'Текст'
