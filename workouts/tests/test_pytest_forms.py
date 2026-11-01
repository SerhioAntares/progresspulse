"""Тесты формы сброса пароля."""

from unittest.mock import patch

import pytest

from workouts.forms import AsyncPasswordResetForm


@pytest.mark.django_db
@patch("workouts.forms.send_password_reset_email.delay")
def test_form_calls_celery_delay(mock_delay, user):
    """Форма вызывает send_password_reset_email.delay, а не синхронно."""
    form = AsyncPasswordResetForm(data={"email": user.email})
    assert form.is_valid()
    form.save(domain_override="test.com", from_email="noreply@test.com")
    mock_delay.assert_called_once()
    kwargs = mock_delay.call_args.kwargs
    assert kwargs["to_email"] == user.email
    for _, value in kwargs["context"].items():
        assert isinstance(value, (str | int | float | bool | type(None)))
