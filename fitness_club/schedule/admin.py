from django.contrib import admin
from .models import ClassTemplate, ClassSession


@admin.register(ClassTemplate)
class ClassTemplateAdmin(admin.ModelAdmin):
    list_display = ('title', 'trainer', 'weekday', 'start_time', 'capacity', 'is_active')
    list_filter = ('weekday', 'is_active')


@admin.register(ClassSession)
class ClassSessionAdmin(admin.ModelAdmin):
    list_display = ('date', 'start_at', 'trainer', 'room', 'capacity', 'status', 'is_active')
    list_filter = ('status', 'is_active')
    date_hierarchy = 'date'
