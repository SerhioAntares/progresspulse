"""Celery tasks для приложения workouts."""

from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string


@shared_task
def send_password_reset_email(
    subject_template_name: str,
    email_template_name: str,
    context: dict,
    from_email: str,
    to_email: str,
    html_email_template_name: str | None = None,
) -> None:
    """Отправляет письмо сброса пароля (асинхронно, через Celery)."""
    subject = "".join(render_to_string(subject_template_name, context).splitlines())
    message = render_to_string(email_template_name, context)
    html_message = None
    if html_email_template_name:
        html_message = render_to_string(html_email_template_name, context)
    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[to_email],
        html_message=html_message,
    )
