"""Тесты для моделей приложения workouts."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from workouts.models import Plan, Group, Exercise, Log


class PlanModelTest(TestCase):
    """Все тесты для модели Plan."""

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

    def test_status(self) -> None:
        """Проверяет все статусы плана."""
        # INACTIVE
        self.assertEqual(self.plan.status, 'inactive')
        
        # ACTIVE
        self.plan.start_date = date.today()
        self.plan.save()
        plan = Plan.objects.get(pk=self.plan.pk)
        self.assertEqual(plan.status, 'active')
        
        # COMPLETED
        self.plan.start_date = date.today() - timedelta(days=30)
        self.plan.save()
        plan = Plan.objects.get(pk=self.plan.pk)
        self.assertEqual(plan.status, 'completed')

    def test_is_user_liked(self) -> None:
        """Проверяет, поставил ли пользователь лайк."""
        user2 = get_user_model().objects.create_user(username='testuser2', password='testpass123')
        self.assertFalse(self.plan.is_user_liked(user2))
        
        self.plan.liked_users.add(user2)
        self.assertTrue(self.plan.is_user_liked(user2))
        

class GroupModelTest(TestCase):
    """Все тесты для модели Group."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            user=self.user,
            progress=10
        )

    def test_clean_valid(self) -> None:
        """Проверяет, что clean() не вызывает ошибку при выбранном дне."""
        group = Group(name='Test Group', plan=self.plan, monday=True)
        try:
            group.clean()
        except ValidationError:
            self.fail("clean() вызвал ошибку для валидных данных")

    def test_clean_invalid(self) -> None:
        """Проверяет, что clean() вызывает ошибку, если не выбран ни один день."""
        group = Group(name='Test Group', plan=self.plan)
        with self.assertRaises(ValidationError):
            group.clean()

    def test_name_and_days(self) -> None:
        """Проверяет форматирование названия и дней."""
        group = Group(
            name='Test Group',
            plan=self.plan,
            monday=True,
            wednesday=True,
            friday=True
        )
        result = group.name_and_days()
        self.assertEqual(result, 'Test Group Пн Ср Пт')


class ExerciseModelTest(TestCase):
    """Все тесты для модели Exercise."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            user=self.user,
            progress=10
        )
        self.group = Group.objects.create(
            name='Test Group',
            plan=self.plan,
            monday=True
        )

    def test_quantity(self) -> None:
        """Проверяет расчет количества с учетом прогрессии."""
        exercise = Exercise.objects.create(
            name='Push ups',
            group=self.group,
            unit='reps',
            base_value=10,
            progress=10
        )
        self.assertEqual(exercise.quantity(0), 10)
        self.assertEqual(exercise.quantity(5), 15)
        self.assertEqual(exercise.quantity(10), 20)

    def test_get_unit(self) -> None:
        """Проверяет правильное склонение единиц измерения."""
        exercise = Exercise.objects.create(
            name='Test',
            group=self.group,
            unit='reps',
            base_value=1,
            progress=10
        )
        self.assertIn('Повторение', exercise.get_unit())
        
        exercise.base_value = 2
        self.assertIn('Повторения', exercise.get_unit())
        
        exercise.base_value = 5
        self.assertIn('Повторений', exercise.get_unit())


class LogModelTest(TestCase):
    """Все тесты для модели Log."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_str(self) -> None:
        """Проверяет строковое представление Log."""
        log = Log.objects.create(
            user=self.user,
            date=date(2024, 1, 1),
            status='done'
        )
        self.assertIn('2024-01-01', str(log))
        self.assertIn('done', str(log))