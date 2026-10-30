"""Главные маршруты проекта progresspulse.

Содержит:
- Админка
- Главная и велком страницы
- Аутентификация и управление профилем
- CRUD операции с планами тренировок
- Действия с планами
- Логирование тренировок и календарь активности
"""

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, reverse_lazy
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from workouts import views as workouts_views
from workouts.forms import AsyncPasswordResetForm

urlpatterns = [
    # Админка
    path("admin/", admin.site.urls),
    # Документация API
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # API
    path("api/", include("workouts.api_urls")),
    # Главная и велком страницы
    path("", workouts_views.index, name="home"),
    path("welcome/", workouts_views.welcome, name="welcome"),
    # Аутентификация и управление профилем
    path("register/", workouts_views.register, name="register"),
    # Кастомный сброс пароля (через Celery)
    path(
        "accounts/password_reset/",
        auth_views.PasswordResetView.as_view(
            form_class=AsyncPasswordResetForm,
            template_name="registration/password_reset_form.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "accounts/password_reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "accounts/reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="registration/password_reset_confirm.html",
            success_url=reverse_lazy("password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    path(
        "accounts/reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
    # Стандартные маршруты Django (логин, выход и т.д.)
    path("accounts/", include("django.contrib.auth.urls")),
    path("profile/", workouts_views.profile_view, name="profile"),
    # CRUD операции с планами тренировок
    path("create/", workouts_views.plan_create, name="plan_create"),
    path("plans/", workouts_views.plan_list, name="plans"),
    path("plans/top/", workouts_views.plans_top, name="plans_top"),
    path("plans/<int:plan_id>/", workouts_views.plan_detail, name="plan_detail"),
    path("plans/<int:plan_id>/edit/", workouts_views.plan_edit, name="plan_edit"),
    path("plans/<int:plan_id>/groups/", workouts_views.group_form, name="group_form"),
    path(
        "groups/<int:group_id>/exercises/",
        workouts_views.exercise_form,
        name="exercise_form",
    ),
    # Действия с планами
    path(
        "plans/<int:plan_id>/activate/",
        workouts_views.plan_activate,
        name="plan_activate",
    ),
    path(
        "plans/<int:plan_id>/deactivate/",
        workouts_views.plan_deactivate,
        name="plan_deactivate",
    ),
    path("plans/<int:plan_id>/publish/", workouts_views.plan_publish, name="plan_publish"),
    path("plans/<int:plan_id>/copy/", workouts_views.copy_plan, name="copy_plan"),
    path("plans/<int:plan_id>/delete/", workouts_views.plan_delete, name="plan_delete"),
    path("plans/<int:plan_id>/like/", workouts_views.like_plan, name="like_plan"),
    # Логирование тренировок и календарь активности
    path("today/", workouts_views.today_workout, name="today_workout"),
    path("log/", workouts_views.log_a_day, name="log_a_day"),
    path("log/delete/", workouts_views.log_delete, name="log_delete"),
    path("activity_calendar/", workouts_views.activity_calendar, name="activity_calendar"),
    path(
        "activity_calendar/<int:year>/<int:month>/",
        workouts_views.activity_calendar,
        name="activity_calendar_by_date",
    ),
]

# Добавляем Debug Toolbar только в режиме DEBUG
if settings.DEBUG:
    import debug_toolbar

    urlpatterns = [
        path("__debug__/", include(debug_toolbar.urls)),
    ] + urlpatterns
