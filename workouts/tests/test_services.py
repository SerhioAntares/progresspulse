"""Тесты для сервисного слоя приложения workouts."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from workouts.models import Plan, Group, Exercise
from workouts.services import ex_for_day, likes_counter

class ServiсesTest(TestCase):
    """Тесты для сервисных функций."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            description='Test Description',
            user=self.user,
            progress=10,
            is_public=True
        )

    def test_ex_for_day(self) -> None:
        """Проверяет, что метод возвращает упражнения для конкретного дня."""
        group = Group.objects.create(
            name='Test Group',
            plan=self.plan,
            monday=True
        )
        exercise = Exercise.objects.create(
            name='Push ups',
            group=group,
            unit='reps',
            base_value=10,
            progress=10
        )
        
        result = ex_for_day(self.plan, day=0, day_of_week=0)
        self.assertIn((exercise.name, exercise.id), result)
        self.assertIsNotNone(result[(exercise.name, exercise.id)])

    def test_likes_counter(self) -> None:
        """Проверяет формат счётчика лайков."""
        user2 = get_user_model().objects.create_user(username='testuser2', password='testpass123')
        self.plan.likes_count = 0
        self.plan.user_liked = False
        self.assertEqual(likes_counter(self.plan, user2), '♡ 0')
        
        self.plan.liked_users.add(user2)
        self.plan.likes_count = 1
        self.plan.user_liked = True
        self.assertEqual(likes_counter(self.plan, user2), '❤️ 1')