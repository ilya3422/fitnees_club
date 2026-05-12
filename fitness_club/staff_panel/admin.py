from django.contrib import admin
from .models import AuditLog, ClientNote, ContactRequest, Report, StaffTask, InventoryItem, InventoryTransaction, TrainerSalary


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('actor', 'action', 'object_type', 'object_id', 'created_at')
    list_filter = ('action', 'object_type')
    date_hierarchy = 'created_at'


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'is_processed', 'created_at')
    list_filter = ('is_processed',)
    date_hierarchy = 'created_at'


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'period_start', 'period_end', 'created_by', 'created_at')
    list_filter = ('report_type',)
    date_hierarchy = 'created_at'


@admin.register(ClientNote)
class ClientNoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'author', 'note', 'created_at')
    list_filter = ('created_at',)
    date_hierarchy = 'created_at'


@admin.register(StaffTask)
class StaffTaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assigned_to', 'status', 'priority', 'due_date', 'created_at')
    list_filter = ('status', 'priority')
    date_hierarchy = 'created_at'


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity', 'min_quantity', 'price', 'is_active', 'is_low_stock')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    list_display = ('item', 'type', 'quantity', 'created_by', 'created_at')
    list_filter = ('type',)
    date_hierarchy = 'created_at'


@admin.register(TrainerSalary)
class TrainerSalaryAdmin(admin.ModelAdmin):
    list_display = ('trainer', 'period_start', 'period_end', 'base_amount', 'bonus', 'total', 'is_paid')
    list_filter = ('is_paid',)
    date_hierarchy = 'created_at'
