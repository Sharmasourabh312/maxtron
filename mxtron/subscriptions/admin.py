from django.contrib import admin
from .models import User, Plan, UserSubscription


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'is_active', 'date_joined')
    search_fields = ('email', 'name')


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'duration_days', 'created_at')


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'start_date', 'end_date', 'status', 'created_at')
    list_filter = ('status', 'plan')
    search_fields = ('user__email', 'plan__name')
