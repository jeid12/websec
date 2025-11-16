from django.contrib import admin
from .models import Profile, AdminSecret

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'avatar', 'created_at']
    search_fields = ['user__username']

@admin.register(AdminSecret)
class AdminSecretAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'created_at']
    search_fields = ['key']
