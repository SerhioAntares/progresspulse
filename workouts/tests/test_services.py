"""Тесты для сервисного слоя приложения workouts."""

from django.contrib.auth import get_user_model
from django.test import TestCase

from workouts.models import Exercise, Group, Plan
from workouts.services import ex_for_day


class ServiсesTest(TestCase):
    """Тесты для сервисных функций."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(username="testuser", password="testpass123")
        self.plan = Plan.objects.create(
            name="Test Plan",
            description="Test Description",
            user=self.user,
            progress=10,
            is_public=True,
        )

    def test_ex_for_day(self) -> None:
        """Проверяет, что метод возвращает упражнения для конкретного дня."""
        group = Group.objects.create(name="Test Group", plan=self.plan, monday=True)
        exercise = Exercise.objects.create(name="Push ups", group=group, unit="reps", base_value=10, progress=10)

        result = ex_for_day(self.plan, day=0, day_of_week=0)
        self.assertIn((exercise.name, exercise.id), result)
        self.assertIsNotNone(result[(exercise.name, exercise.id)])
