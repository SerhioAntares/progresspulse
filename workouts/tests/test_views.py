"""Тесты для вьюх приложения workouts."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from workouts.models import Plan, Group, Exercise, Log
from django.contrib.messages import get_messages
from datetime import date


class PlanCreateViewTest(TestCase):
    """Тесты для создания плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_plan_create_get(self) -> None:
        """Проверяет, что GET запрос возвращает форму создания плана."""
        response = self.client.get(reverse('plan_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'plan_form.html')

    def test_plan_create_post(self) -> None:
        """Проверяет, что POST запрос создает план."""
        data = {
            'name': 'Test Plan',
            'description': 'Test Description',
            'progress': 10,
        }
        response = self.client.post(reverse('plan_create'), data)
        self.assertEqual(Plan.objects.count(), 1)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/groups/', response.url)

    def test_plan_create_unauthenticated(self) -> None:
        """Проверяет, что неавторизованный пользователь перенаправляется на логин."""
        self.client.logout()
        response = self.client.get(reverse('plan_create'))
        self.assertEqual(response.status_code, 302)

class PlanEditViewTest(TestCase):
    """Тесты для редактирования плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = get_user_model().objects.create_user(
            username='otheruser',
            password='testpass456'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            description='Test Description',
            user=self.user,
            progress=10,
            is_public=True
        )
        self.client.login(username='testuser', password='testpass123')

    def test_plan_edit_get(self) -> None:
        """Проверяет, что GET запрос возвращает форму редактирования."""
        response = self.client.get(reverse('plan_edit', kwargs={'plan_id': self.plan.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'plan_form.html')

    def test_plan_edit_post(self) -> None:
        """Проверяет, что POST запрос обновляет план."""
        data = {
            'name': 'Updated Plan',
            'description': 'Updated Description',
            'progress': 20,
        }
        response = self.client.post(
            reverse('plan_edit', kwargs={'plan_id': self.plan.id}),
            data
        )

        self.plan.refresh_from_db()
        self.assertEqual(self.plan.name, 'Updated Plan')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/groups/', response.url)

    def test_plan_edit_other_user(self) -> None:
        """Проверяет, что другой пользователь не может редактировать план."""
        self.client.logout()
        self.client.login(username='otheruser', password='testpass456')
        response = self.client.get(reverse('plan_edit', kwargs={'plan_id': self.plan.id}))

        self.assertEqual(response.status_code, 302)
        self.assertIn('plans', response.url)

        messages = get_messages(response.wsgi_request)
        self.assertTrue(any('План не является вашим' in str(m) for m in messages))

    def test_cannot_edit_other_users_exercise_via_post(self) -> None:
        """Проверяет, что пользователь не может отредактировать 
        чужие упражнения, если изменит скрытое поле id в формсете.

        Примечание:
        INITIAL_FORMS='1' важен: без него формсет считает форму
        новой и игнорирует чужой id, из-за чего тест перестаёт
        ловить регрессию."""
        
        self.group = Group.objects.create(
            name = 'Group', 
            plan = self.plan, 
            monday = True,
            tuesday = True,
            wednesday = True,
            thursday = True,
            friday = True,
            saturday = True,
            sunday = True)
        self.other_plan = Plan.objects.create(
            name='Test Plan2',
            description='Test Description',
            user=self.other_user,
            progress=10,
            is_public=True
        )
        self.other_group = Group.objects.create(
            name = 'OtherGroup', 
            plan = self.other_plan, 
            monday = True,
            tuesday = True,
            wednesday = True,
            thursday = True,
            friday = True,
            saturday = True,
            sunday = True)
        self.victim_exercise = Exercise.objects.create(
            name = 'TestEx', 
            unit = 'reps',
            base_value = 10, 
            progress = 5, 
            group = self.other_group)
        data = {
            'form-TOTAL_FORMS': '1',
            'form-INITIAL_FORMS': '1',
            'form-MIN_NUM_FORMS': '0',
            'form-MAX_NUM_FORMS': '1000',
            'form-0-id': self.victim_exercise.id,   # подставляем чужой id
            'form-0-name': 'Hacked',
            'form-0-base_value': '99',
            'form-0-progress': '13',
            'form-0-unit': 'reps'}
        response = self.client.post(reverse('exercise_form', kwargs={'group_id': self.group.id}), data)
        self.victim_exercise.refresh_from_db()
        self.assertIn(response.status_code, [200, 302])
        self.assertEqual(self.victim_exercise.name, 'TestEx')
        self.assertEqual(self.victim_exercise.base_value, 10)
        self.assertEqual(self.victim_exercise.group_id, self.other_group.id)
        self.assertTrue(Exercise.objects.filter(id=self.victim_exercise.id).exists())


class PlanListViewTest(TestCase):
    """Тесты для списка планов."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.plan1 = Plan.objects.create(
            name='A Plan',
            user=self.user,
            progress=10
        )
        self.plan2 = Plan.objects.create(
            name='Z Plan',
            user=self.user,
            progress=20,
            start_date=date.today()
        )
        self.client.login(username='testuser', password='testpass123')

    def test_plan_list_get(self) -> None:
        """Проверяет, что страница планов доступна."""
        response = self.client.get(reverse('plans'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'plan_list.html')

    def test_plan_list_sorting(self) -> None:
        """Проверяет, что планы сортируются правильно."""
        response = self.client.get(reverse('plans'))
        plan_list = response.context['plans']
        plan_names = [plan.name for plan in plan_list]
        self.assertLess(plan_names.index('Z Plan'), plan_names.index('A Plan'))

class PlanDetailViewTest(TestCase):
    """Тесты для детального просмотра плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = get_user_model().objects.create_user(
            username='otheruser',
            password='testpass456'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            description='Test Description',
            user=self.user,
            progress=10,
            is_public=False
        )
        self.client.login(username='testuser', password='testpass123')

    def test_plan_detail_get(self) -> None:
        """Проверяет, что страница деталей плана доступна."""
        response = self.client.get(reverse('plan_detail', kwargs={'plan_id': self.plan.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'plan_detail.html')

    def test_plan_detail_private_other_user(self) -> None:
        """Проверяет, что другой пользователь не видит приватный план."""
        self.client.logout()
        self.client.login(username='otheruser', password='testpass456')
        response = self.client.get(reverse('plan_detail', kwargs={'plan_id': self.plan.id}))

        self.assertEqual(response.status_code, 302)
        self.assertIn('plans', response.url)


class CopyPlanViewTest(TestCase):
    """Тесты для копирования плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = get_user_model().objects.create_user(
            username='otheruser',
            password='testpass456'
        )
        self.plan = Plan.objects.create(
            name='Original Plan',
            description='Original Description',
            user=self.other_user,
            progress=10,
            is_public=True
        )
        self.client.login(username='testuser', password='testpass123')

    def test_copy_plan(self) -> None:
        """Проверяет, что публичный план копируется."""
        response = self.client.post(reverse('copy_plan', kwargs={'plan_id': self.plan.id}))

        self.assertEqual(self.user.plans.count(), 1)

        copied_plan = Plan.objects.exclude(id=self.plan.id).first()
        self.assertEqual(copied_plan.user, self.user)

    def test_copy_plan_private(self) -> None:
        """Проверяет, что приватный план нельзя скопировать."""
        self.plan.is_public = False
        self.plan.save()
        response = self.client.post(reverse('copy_plan', kwargs={'plan_id': self.plan.id}))

        self.assertEqual(self.user.plans.count(), 0)

        messages = get_messages(response.wsgi_request)
        self.assertTrue(any('Копировать можно только публичные планы' in str(m) for m in messages))


class TodayWorkoutViewTest(TestCase):
    """Тесты для страницы тренировки на сегодня."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.plan = Plan.objects.create(
            name='Test Plan',
            user=self.user,
            progress=10,
            start_date=date.today()
        )
        self.group = Group.objects.create(
            name='Test Group',
            plan=self.plan,
            monday=True,
            tuesday=True,
            wednesday=True,
            thursday=True,
            friday=True,
            saturday=True,
            sunday=True
        )
        self.exercise = Exercise.objects.create(
            name='Push ups',
            group=self.group,
            unit='reps',
            base_value=10,
            progress=10
        )
        self.client.login(username='testuser', password='testpass123')

    def test_today_workout_get(self) -> None:
        """Проверяет, что страница today_workout доступна."""

        response = self.client.get(reverse('today_workout'))
        self.assertEqual(response.status_code, 200)

    def test_today_workout_has_exercises(self) -> None:
        """Проверяет, что на странице отображаются упражнения для понедельника."""

        response = self.client.get(reverse('today_workout'))
        self.assertTrue(any(ex[0] == 'Push ups' for ex in response.context['ex_to_do']))

class LogADayViewTest(TestCase):
    """Тесты для логирования дня."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_log_a_day_post(self) -> None:
        """Проверяет, что POST запрос создает запись."""
        data = {
            'day': 1,
            'month': 1,
            'year': 2024,
            'status': 'done'
        }

        response = self.client.post(reverse('log_a_day'), data)

        self.assertEqual(Log.objects.count(), 1)

    def test_log_delete(self) -> None:
        """Проверяет, что метод удаляет запись."""
        Log.objects.create(
            user=self.user,
            date=date(2024, 1, 1),
            status='done'
        )
        data = {
            'day': 1,
            'month': 1,
            'year': 2024,
        }

        response = self.client.post(reverse('log_delete'), data)

        self.assertEqual(Log.objects.count(), 0)

    def test_log_delete_today(self) -> None:
        """Проверяет, что без параметров удаляется запись за сегодня."""
        Log.objects.create(
            user=self.user,
            date=date.today(),
            status='done'
        )
        response = self.client.post(reverse('log_delete'))
        self.assertEqual(Log.objects.count(), 0)


class ActivityCalendarViewTest(TestCase):
    """Тесты для календаря активности."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        Log.objects.create(
            user=self.user,
            date=date(2024, 1, 1),
            status='done'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_activity_calendar_get(self) -> None:
        """Проверяет, что календарь доступен."""

        response = self.client.get(reverse('activity_calendar'))
        self.assertEqual(response.status_code, 200)

    def test_activity_calendar_with_date(self) -> None:
        """Проверяет, что календарь с датой работает."""

        response = self.client.get(reverse('activity_calendar_by_date', kwargs={'year': 2024, 'month': 1}))

        found = False
        for week in response.context['activity_calendar']:
            for day in week:
                if day[0] == 1 and day[1] is not None:
                    status = day[1]
                    found = True
        self.assertTrue(found)
        if found:
            self.assertEqual(status, 'done')