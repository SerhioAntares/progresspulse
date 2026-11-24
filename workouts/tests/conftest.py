"""Общие фикстуры для pytest-тестов."""

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from workouts.tests.factories import PlanFactory, UserFactory


@pytest.fixture
def user(db):
    """Обычный авторизованный пользователь."""
    return UserFactory()


@pytest.fixture
def another_user(db):
    """Второй пользователь — для тестов на права доступа."""
    return UserFactory()


@pytest.fixture
def client_logged_in(db, client, user):
    """Django test client, залогиненный под `user`."""
    client.login(username=user.username, password="testpass123")
    return client


@pytest.fixture
def plan(user):
    """План, принадлежащий `user`."""
    return PlanFactory(user=user)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return api_client
