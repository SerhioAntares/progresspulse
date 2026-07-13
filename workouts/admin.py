"""
Настройки административной панели Django для приложения workouts.

Регистрирует модели Plan, Group, Exercise, Log с кастомными настройками
отображения и поиска для удобного управления данными.
"""

from django.contrib import admin
from .models import Plan, Group, Exercise, Log

class Plan_settings(admin.ModelAdmin):
    list_display = ['name', 'user', 'progress', 'is_public', 'start_date']
    search_fields = ['name', 'user__username']

class Group_settings(admin.ModelAdmin):
    list_display = ['name', 'plan']
    search_fields = ['name', 'plan__name']

class Exercise_settings(admin.ModelAdmin):
    list_display = ['name', 'group', 'unit', 'base_value']
    search_fields = ['name', 'group__name']

class Log_settings(admin.ModelAdmin):
    list_display = ['user', 'date', 'status']
    search_fields = ['user__username']

admin.site.register(Plan, Plan_settings)
admin.site.register(Group, Group_settings)
admin.site.register(Exercise, Exercise_settings)
admin.site.register(Log, Log_settings)