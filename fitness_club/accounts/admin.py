from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile, TrainerProfile, StaffRole, Referral


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_staff', 'is_trainer_account')
    list_filter = ('is_staff', 'is_trainer_account', 'is_staff_member', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительно', {'fields': ('phone', 'is_trainer_account', 'is_staff_member')}),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'level', 'total_xp')


@admin.register(TrainerProfile)
class TrainerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'slug', 'experience_years', 'is_featured', 'is_active')


@admin.register(StaffRole)
class StaffRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    list_display = ('referrer', 'referred', 'bonus_points', 'created_at')

