"""Celery tasks для приложения workouts."""

import smtplib

from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string


def _send_email_sync(
    subject_template_name: str,
    email_template_name: str,
    context: dict,
    from_email: str,
    to_email: str,
    html_email_template_name: str | None = None,
) -> None:
    """Синхронная отправка письма (используется в Celery и как fallback)."""
    subject = "".join(render_to_string(subject_template_name, context).splitlines()).strip()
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


@shared_task(
    autoretry_for=(smtplib.SMTPException, ConnectionError, TimeoutError),
    retry_backoff=60,  # 3 повтора: через 60, 120 и 240 секунд
    retry_kwargs={"max_retries": 3},  # максимум 3 попытки
    retry_jitter=False,
)
def send_password_reset_email(
    subject_template_name: str,
    email_template_name: str,
    context: dict,
    from_email: str,
    to_email: str,
    html_email_template_name: str | None = None,
) -> None:
    """Отправляет письмо сброса пароля (асинхронно, через Celery)."""
    _send_email_sync(
        subject_template_name=subject_template_name,
        email_template_name=email_template_name,
        context=context,
        from_email=from_email,
        to_email=to_email,
        html_email_template_name=html_email_template_name,
    )
