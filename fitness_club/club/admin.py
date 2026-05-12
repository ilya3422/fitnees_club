from django.contrib import admin
from .models import ClubInfo, Room, FAQItem, Trainer, Review, AdditionalService, ServiceBooking, TrainerAvailability, PersonalTrainingBooking


@admin.register(ClubInfo)
class ClubInfoAdmin(admin.ModelAdmin):
    pass


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity')


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    list_display = ('question', 'order', 'category')
    list_editable = ('order',)


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialization', 'experience_years', 'is_featured', 'is_active')
    list_filter = ('is_featured', 'is_active', 'specialization')
    prepopulated_fields = {'slug': ('first_name', 'last_name')}


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'trainer', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating')


@admin.register(AdditionalService)
class AdditionalServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'duration_minutes', 'is_active')
    list_filter = ('is_active',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ServiceBooking)
class ServiceBookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'service', 'date', 'start_time', 'status')
    list_filter = ('status',)


@admin.register(TrainerAvailability)
class TrainerAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('trainer', 'day_of_week', 'start_time', 'end_time', 'is_available')
    list_filter = ('day_of_week', 'is_available')


@admin.register(PersonalTrainingBooking)
class PersonalTrainingBookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'trainer', 'date', 'start_time', 'status')
    list_filter = ('status',)

