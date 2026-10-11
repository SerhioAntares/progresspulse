"""
Настройки административной панели Django для приложения workouts.

Регистрирует модели Plan, Group, Exercise, Log с кастомными настройками
отображения и поиска для удобного управления данными.
"""

from django.contrib import admin

from .models import Exercise, Group, Log, Plan


@admin.register(Plan)
class Plan_settings(admin.ModelAdmin):
    list_display = ["name", "user", "progress", "is_public", "start_date"]
    search_fields = ["name", "user__username"]


@admin.register(Group)
class Group_settings(admin.ModelAdmin):
    list_display = ["name", "plan"]
    search_fields = ["name", "plan__name"]


@admin.register(Exercise)
class Exercise_settings(admin.ModelAdmin):
    list_display = ["name", "group", "unit", "base_value"]
    search_fields = ["name", "group__name"]


@admin.register(Log)
class Log_settings(admin.ModelAdmin):
    list_display = ["user", "date", "status"]
    search_fields = ["user__username"]
