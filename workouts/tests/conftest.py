"""Общие фикстуры для pytest-тестов."""

import pytest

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
