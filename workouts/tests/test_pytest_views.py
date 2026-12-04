"""pytest тесты для вьюх приложения workouts."""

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
