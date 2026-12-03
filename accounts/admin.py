from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'city', 'preferred_transport', 'created_at']
    search_fields = ['user__username', 'user__email', 'user__first_name', 'phone_number', 'city']
    list_filter = ['preferred_transport', 'created_at']
