"""Конфигурация приложения workouts."""

from django.apps import AppConfig


class WorkoutsConfig(AppConfig):
    """Конфигурация приложения workouts."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "workouts"

    def ready(self):
        import workouts.signals  # noqa: F401
