"""Формы для приложения workouts.

Содержит:
- Формы для аутентификации и управления профилем
- Формы для создания и редактирования планов тренировок
- Формы для управления группами и упражнениями
- Формсеты для массового редактирования
"""

import logging

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordResetForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.forms import inlineformset_factory, modelformset_factory

from workouts.constants import MAX_EXERCISES_PER_GROUP, MAX_GROUPS_PER_PLAN
from workouts.models import Exercise, Group, Plan
from workouts.tasks import _send_email_sync, send_password_reset_email
from workouts.validators import validate_no_forbidden_words, validate_no_special_chars

logger = logging.getLogger("workouts")


class UniqueEmailMixin:
    """Миксин для проверки уникальности email."""

    def clean_email(self) -> str:
        email = self.cleaned_data.get("email")
        if not email:
            return email
        users_with_same_email = get_user_model().objects.filter(email__iexact=email)
        if self.instance and self.instance.id:
            users_with_same_email = users_with_same_email.exclude(pk=self.instance.pk)
        if users_with_same_email.exists():
            raise ValidationError("Пользователь с таким email уже существует")
        return email


class ProfileEditForm(UniqueEmailMixin, forms.ModelForm):
    """Форма для редактирования профиля пользователя.

    Поля/атрибуты:
        email (str): адрес электронной почты

    Методы:
        clean_email(): проверяет, что email не занят другим пользователем
    """

    class Meta:
        model = get_user_model()
        fields = ["email"]


class RegistrationForm(UniqueEmailMixin, UserCreationForm):
    """Форма регистрации пользователя.

    Поля/атрибуты:
        username (str): имя пользователя
        email (str): адрес электронной почты
        password1 (str): пароль
        password2 (str): подтверждение пароля

    Методы:
        clean_email(): проверяет, что email не занят другим пользователем
    """

    username = forms.CharField(
        label="Имя пользователя",
        max_length=150,
        validators=[validate_no_special_chars, validate_no_forbidden_words],
        help_text="Обязательное поле. Не более 150 символов. Только буквы, цифры и символы @/./+/-/_",
    )

    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput,
        help_text="Придумайте надежный пароль (минимум 8 символов).",
    )

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "password1", "password2"]


class PlanForm(forms.ModelForm):
    """Форма создания тренировочного плана.

    Поля/атрибуты:
        name (str): название
        progress (int): процент ежедневного увеличения нагрузки
        description (str): описание
    """

    progress = forms.IntegerField(
        label="Процент ежедневного увеличения нагрузки",
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        widget=forms.NumberInput(attrs={"min": 0, "max": 100, "step": 1}),
        help_text="от 0 до 100",
    )

    name = forms.CharField(
        label="Название",
        validators=[validate_no_special_chars, validate_no_forbidden_words],
        error_messages={"required": "Введите название плана"},
    )

    description = forms.CharField(
        label="Описание",
        widget=forms.Textarea,
        validators=[validate_no_special_chars, validate_no_forbidden_words],
        required=False,
    )

    class Meta:
        model = Plan
        fields = ["name", "progress", "description"]


class GroupForm(forms.ModelForm):
    """Форма создания комплекса упражнений.

    Поля/атрибуты:
        name (str): название комплекса
        monday (bool): выполняется по понедельникам
        tuesday (bool): выполняется по вторникам
        wednesday (bool): выполняется по средам
        thursday (bool): выполняется по четвергам
        friday (bool): выполняется по пятницам
        saturday (bool): выполняется по субботам
        sunday (bool): выполняется по воскресеньям
    """

    name = forms.CharField(
        label="Название",
        widget=forms.TextInput(attrs={"required": True}),
        validators=[validate_no_special_chars, validate_no_forbidden_words],
        error_messages={"required": "Введите название комплекса"},
    )

    class Meta:
        model = Group
        fields = [
            "name",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
        ]


class ExerciseForm(forms.ModelForm):
    """Форма создания упражнения.

    Поля/атрибуты:
        name (str): название упражнения
        unit (str): мера измерения (повторения, секунды, минуты)
        base_value (int): стартовое значение для первого дня
        progress (int): процент увеличения нагрузки
    """

    name = forms.CharField(
        required=True,
        label="Название",
        max_length=50,
        widget=forms.TextInput(attrs={"required": True}),
        validators=[validate_no_special_chars, validate_no_forbidden_words],
        error_messages={
            "required": "Введите название упражнения",
            "max_length": "Название не может быть длиннее 50 символов",
        },
    )

    base_value = forms.IntegerField(
        required=True,
        label="Базовое значение",
        widget=forms.NumberInput(attrs={"required": True, "min": 1, "max": 10000}),
        validators=[MinValueValidator(1), MaxValueValidator(10000)],
        error_messages={
            "required": "Введите базовое значение",
            "invalid": "Введите число",
        },
    )

    progress = forms.IntegerField(
        required=True,
        label="Процент увеличения нагрузки",
        widget=forms.NumberInput(attrs={"required": True, "min": 0, "max": 100, "step": "1"}),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        error_messages={"required": "Введите процент увеличения"},
    )

    class Meta:
        model = Exercise
        fields = ["name", "unit", "base_value", "progress"]


ExerciseFormSet = modelformset_factory(
    Exercise,
    form=ExerciseForm,
    extra=MAX_EXERCISES_PER_GROUP,
    max_num=MAX_EXERCISES_PER_GROUP,
    can_delete=False,
)
"""Формсет для управления упражнениями в группе."""

GroupFormSet = inlineformset_factory(
    Plan,
    Group,
    form=GroupForm,
    extra=MAX_GROUPS_PER_PLAN,
    max_num=MAX_GROUPS_PER_PLAN,
    can_delete=False,
)
"""Формсет для управления комплексами в плане."""


class AsyncPasswordResetForm(PasswordResetForm):
    """Форма сброса пароля, отправляющая письмо через Celery."""

    def send_mail(
        self,
        subject_template_name: str,
        email_template_name: str,
        context: dict,
        from_email: str,
        to_email: str,
        html_email_template_name: str | None = None,
    ) -> None:
        """Вместо синхронной отправки — ставит задачу в Celery."""

        safe_context = {
            "email": to_email,
            "domain": context.get("domain"),
            "site_name": context.get("site_name"),
            "uid": context.get("uid"),
            "token": context.get("token"),
            "protocol": context.get("protocol"),
        }
        try:
            send_password_reset_email.delay(
                subject_template_name=subject_template_name,
                email_template_name=email_template_name,
                context=safe_context,
                from_email=from_email,
                to_email=to_email,
                html_email_template_name=html_email_template_name,
            )
        except Exception as e:
            logger.warning(f"Celery error: {e}. Sending synchronously.")
            _send_email_sync(
                subject_template_name=subject_template_name,
                email_template_name=email_template_name,
                context=safe_context,
                from_email=from_email,
                to_email=to_email,
                html_email_template_name=html_email_template_name,
            )
