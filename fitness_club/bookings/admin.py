from django.contrib import admin
from .models import Booking, Attendance


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'session', 'status', 'booked_at', 'source')
    list_filter = ('status', 'source')
    date_hierarchy = 'booked_at'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('user', 'session', 'checked_in_at', 'checked_in_by', 'spent_session', 'xp_earned')
    list_filter = ('spent_session',)
    date_hierarchy = 'checked_in_at'
