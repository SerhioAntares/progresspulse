"""Все тесты REST API."""

from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from datetime import date
from workouts.models import Plan, Log

class PlanListAPITest(APITestCase):
    """Тесты списка своих планов."""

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
            name='B Plan',
            user=self.user,
            progress=20,
            start_date=date.today()
        )
        self.other_user = get_user_model().objects.create_user(
            username='testuser2',
            password='testpass123'
        )
        self.plan3 = Plan.objects.create(
            name='C Plan',
            user=self.other_user,
            progress=30
        )
        self.plan4 = Plan.objects.create(
            name='D Plan',
            user=self.other_user,
            progress=40,
            start_date=date.today()
        )
        self.client.login(username='testuser', password='testpass123')

    def test_plan_list_authorised(self) -> None:
        """Проверяет список планов авторизованного пользователя."""
        response = self.client.get(reverse('plan-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('count', response.data)
        self.assertIn('results', response.data)
        for result in response.data['results']:
            self.assertEqual(result['user_name'], 'testuser')
        self.assertEqual(len(response.data['results']), response.data['count'])
        self.assertEqual(response.data['count'], 2)

    def test_plan_list_unauthorised(self) -> None:
        """Проверяет список планов неавторизованного пользователя."""
        self.client.logout()
        response = self.client.get(reverse('plan-list'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

class PlanDetailAPITest(APITestCase):
    """Тесты подробного просмотра плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = get_user_model().objects.create_user(
            username='testuser2',
            password='testpass123'
        )
        self.plan1 = Plan.objects.create(
            name='A Plan',
            user=self.user,
            progress=5
        )
        self.plan2 = Plan.objects.create(
            name='B Plan',
            user=self.other_user,
            progress=10,
            is_public=False
        )
        self.plan3 = Plan.objects.create(
            name='C Plan',
            user=self.other_user,
            progress=15,
            is_public=True
        )
        self.client.login(username='testuser', password='testpass123')

    def test_own_plan(self) -> None:
        """Проверяет подробный просмотр своего плана."""
        response = self.client.get(reverse('plan-detail', kwargs={'pk': self.plan1.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user_name'], 'testuser')

    def test_other_private_plan(self) -> None:
        """Проверяет подробный просмотр чужого приватного плана."""
        response = self.client.get(reverse('plan-detail', kwargs={'pk': self.plan2.id}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)

    def test_other_public_plan(self) -> None:
        """Проверяет подробный просмотр чужого публичного плана."""
        response = self.client.get(reverse('plan-detail', kwargs={'pk': self.plan3.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.plan3.name)
        self.assertEqual(response.data['user_name'], 'testuser2')

    def test_anonymous_on_public(self) -> None:
        """Проверяет подробный просмотр публичного плана анонимным пользователем."""
        self.client.logout()
        response = self.client.get(reverse('plan-detail', kwargs={'pk': self.plan3.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.plan3.name)
        self.assertEqual(response.data['user_name'], 'testuser2')

    def test_anonymous_on_private(self) -> None:
        """Проверяет подробный просмотр приватного плана анонимным пользователем."""
        self.client.logout()
        response = self.client.get(reverse('plan-detail', kwargs={'pk': self.plan2.id}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)

class PlanActivateAPITest(APITestCase):
    """Тесты активации плана."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = get_user_model().objects.create_user(
            username='testuser2',
            password='testpass123'
        )
        self.plan1 = Plan.objects.create(
            name='A Plan',
            user=self.user,
            progress=5
        )
        self.plan2 = Plan.objects.create(
            name='B Plan',
            user=self.other_user,
            progress=10
        )
        self.client.login(username='testuser', password='testpass123')

    def test_owner_activates(self) -> None:
        """Проверяет активацию плана владельцем."""
        response = self.client.post(reverse('plan-activate', kwargs={'pk': self.plan1.id}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['plan_status'], 'active')
        self.plan1.refresh_from_db()
        self.assertEqual(self.plan1.start_date, date.today())

    def test_other_user_activates(self) -> None:
        """Проверяет активацию плана другого пользователя."""
        response = self.client.post(reverse('plan-activate', kwargs={'pk': self.plan2.id}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_anonymous_activates(self) -> None:
        """Проверяет активацию плана анонимным пользователем."""
        self.client.logout()
        response = self.client.post(reverse('plan-activate', kwargs={'pk': self.plan1.id}))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_not_allowed(self) -> None:
        """Проверяет GET запрос при активации плана."""
        response = self.client.get(reverse('plan-activate', kwargs={'pk': self.plan1.id}))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

class LogCreateAPITest(APITestCase):
    """Тесты создания отметок о тренировках."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_create_log(self) -> None:
        """Проверяет создание отметки о тренировке."""
        data = {'status': 'done'}
        response = self.client.post(reverse('log-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'done')
        self.assertEqual(response.data['date'], date.today().isoformat())
        self.assertEqual(Log.objects.filter(user=self.user, date=date.today()).count(), 1)

    def test_repeat_post_updates(self) -> None:
        """Проверяет обновление отметки о тренировке."""
        data = {'status': 'done'}
        response = self.client.post(reverse('log-create'), data, format='json')
        data = {'status': 'partial'}
        response = self.client.post(reverse('log-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'partial')
        self.assertEqual(Log.objects.filter(user=self.user, date=date.today()).count(), 1)

    def test_invalid_status(self) -> None:
        """Проверяет создание отметки с неправильным статусом."""
        data = {'status': 'invalid'}
        response = self.client.post(reverse('log-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Log.objects.count(), 0)
        self.assertIn('status', response.data)

    def test_anonymous(self) -> None:
        """Проверяет создание отметки о тренировке анонимным пользователем."""
        self.client.logout()
        data = {'status': 'done'}
        response = self.client.post(reverse('log-create'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Log.objects.count(), 0)

    def test_get_not_allowed(self) -> None:
        """Проверяет GET запрос при создании отметки."""
        response = self.client.get(reverse('log-create'))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

class ActivityCalendarAPITest(APITestCase):
    """Тесты календаря активности."""

    def setUp(self) -> None:
        self.user = get_user_model().objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        Log.objects.create(user=self.user, date=date(2026, 10, 1), status='done')
        Log.objects.create(user=self.user, date=date(2026, 10, 2), status='rest')

    def test_default_month(self) -> None:
        """Проверяет календарь активности на текущий месяц."""
        response = self.client.get(reverse('activity-calendar'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['year'], date.today().year)
        self.assertEqual(response.data['month'], date.today().month)

    def test_specific_month(self) -> None:
        """Проверяет календарь активности на указанный месяц."""
        response = self.client.get(reverse('activity-calendar'), {'year': 2026, 'month': 10})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['days']), 31)
        days_map = {d['day']: d['status'] for d in response.data['days']}
        self.assertEqual(days_map[1], 'done')
        self.assertEqual(days_map[2], 'rest')
        self.assertEqual(days_map[3], None)

    def test_anonymous(self) -> None:
        """Проверяет календарь активности от имени анонимного пользователя."""
        self.client.logout()
        response = self.client.get(reverse('activity-calendar'))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_month(self) -> None:
        """Проверяет календарь активности с неправильным месяцем."""
        response = self.client.get(reverse('activity-calendar'), {'month': 13})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_year(self) -> None:
        """Проверяет календарь активности с неправильным годом."""
        response = self.client.get(reverse('activity-calendar'), {'year': 'abc'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)