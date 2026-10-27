"""Celery tasks для приложения workouts."""

from celery import shared_task


@shared_task
def debug_task(message: str) -> str:
    """Тестовая задача. Печатает сообщение в лог воркера."""
    print(f"DEBUG TASK: {message}")
    return message
