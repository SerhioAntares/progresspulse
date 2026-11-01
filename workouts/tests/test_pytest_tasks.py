"""Тест для Celery-задачи."""

from unittest.mock import patch

from workouts.tasks import send_password_reset_email


@patch("workouts.tasks.send_mail")
@patch("workouts.tasks.render_to_string")
def test_send_password_reset_email_sends_mail(mock_render, mock_send_mail):
    """Задача отправляет письмо через send_mail и с правильными аргументами."""
    mock_render.side_effect = ["Тема письма", "Текст письма"]
    send_password_reset_email(
        subject_template_name="registration/password_reset_subject.txt",
        email_template_name="registration/password_reset_email.html",
        context={"domain": "test.com"},
        from_email="sender@test.test",
        to_email="receiver@test.test",
    )
    mock_send_mail.assert_called_once_with(
        subject="Тема письма",
        message="Текст письма",
        from_email="sender@test.test",
        recipient_list=["receiver@test.test"],
        html_message=None,
    )
