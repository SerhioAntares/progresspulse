"""pytest тесты для вьюх приложения workouts."""

import time
from unittest.mock import patch

import pytest
from django.core.cache import cache

from workouts.forms import AsyncPasswordResetForm


@pytest.mark.django_db
def test_password_reset_view_get(client):
    """GET /accounts/password_reset/ — форма открывается."""
    response = client.get("/accounts/password_reset/")
    assert response.status_code == 200
    assert isinstance(response.context["form"], AsyncPasswordResetForm)


@pytest.mark.django_db
@patch("workouts.forms.send_password_reset_email.delay")
def test_password_reset_view_post(mock_delay, client, user):
    """POST /accounts/password_reset/ — редирект на done, задача в Celery."""
    response = client.post("/accounts/password_reset/", {"email": user.email})
    assert response.status_code == 302
    assert response.url == "/accounts/password_reset/done/"
    mock_delay.assert_called_once()


@pytest.mark.django_db
@patch("workouts.forms.send_password_reset_email.delay")
def test_password_reset_rate_limit(mock_delay, client, user):
    cache.clear()
    for _ in range(5):
        response = client.post("/accounts/password_reset/", {"email": user.email})
        assert response.status_code == 302
    response = client.post("/accounts/password_reset/", {"email": user.email})
    assert response.status_code == 403


@pytest.mark.django_db
def test_login_rate_limit(client, user):
    cache.clear()
    for _ in range(10):
        response = client.post("/accounts/login/", {"username": user.username, "password": "wrong"})
        assert response.status_code != 403
    response = client.post("/accounts/login/", {"username": user.username, "password": "wrong"})
    assert response.status_code == 403


@pytest.mark.django_db
def test_register_rate_limit(client, user):
    cache.clear()
    for i in range(10):
        data = {
            "username": f"user_{i}",
            "email": f"user_{i}@test.com",
            "password1": "testpass1234",
            "password2": "testpass1234",
        }
        response = client.post("/register/", data)
        assert response.status_code != 403
        time.sleep(0.05)
    data = {
        "username": "user_10",
        "email": "user_10@test.com",
        "password1": "testpass1234",
        "password2": "testpass1234",
    }
    response = client.post("/register/", data)
    assert response.status_code == 403
