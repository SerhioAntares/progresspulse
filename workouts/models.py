"""Модели данных для приложения workouts.

Содержит основные модели Plan, Group, Exercise и Log,
и дополнительные TextChoices классы PlanStatus, ExerciseUnit и LogStatus.
Приложение позволяет пользователям создавать планы тренировок,
отслеживать прогресс и видеть активность в календаре.
"""

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from workouts.constants import PLAN_DURATION_DAYS


class PlanStatus(models.TextChoices):
    """Статусы тренировочных планов.

    ACTIVE - план активирован, пользователь выполняет тренировки.
    INACTIVE - план создан, но ещё не активирован.
    COMPLETED - прошло 28 дней с активации, план автоматически завершён.

    Примечание:
            Вынесены в TextChoices так как имеют только 3 состояния.
        Выбранные статусы соответствуют текущим бизнес-требованиям.
    """

    ACTIVE = "active", "Активен"
    INACTIVE = "inactive", "Неактивен"
    COMPLETED = "completed", "Завершен"


class Plan(models.Model):
    """Модель тренировочного плана пользователя.

    Основная сущность приложения. Содержит комплексы упражнений,
    которые выполняются в определённые дни недели.

    Поля/атрибуты:
        name (string): название
        description (string): описание
        user (settings.AUTH_USER_MODEL): владелец
        progress (int): процент ежедневного увеличения нагрузки
        is_public (bool): опубликован ли план
        liked_users (settings.AUTH_USER_MODEL): пользователи поставившие лайк
        start_date (date): дата активации плана

    Методы:
        status(): возвращает статус плана (PlanStatus)
        is_user_liked(): проверяет, поставил ли пользователь лайк
        short_description(): возвращает обрезанное описание

    Примечание:
            В одном плане может быть много комплексов.
        В каждом комплексе может быть много упражнений.
    """

    name = models.CharField(max_length=50, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="plans",
        verbose_name="Создатель плана",
    )
    progress = models.IntegerField(
        verbose_name="Процент ежедневного увеличения нагрузки",
        help_text="Определяет, на сколько процентов будет увеличиваться нагрузка каждый день тренировки.",
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    is_public = models.BooleanField(verbose_name="Опубликован", default=False)
    liked_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="liked_plans",
        verbose_name="Лайкнувшие пользователи",
    )
    start_date = models.DateField(null=True, blank=True, verbose_name="Дата старта плана")

    class Meta:
        indexes = [
            models.Index(fields=["is_public", "-start_date"]),
        ]
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name

    @property
    def status(self) -> PlanStatus:
        """Возвращает статус плана (PlanStatus).

        Определяет статус плана на основе даты старта плана.
        Если дата старта плана не указана, то статус неактивен.
        Если с даты старта до сегодняшнего дня прошло меньше 28 дней, то план активен.
        Если больше - то статус завершён.

        Возвращает:
            PlanStatus: статус плана

        Примечание:
            28 - это стандартный цикл тренировочной программы
        """

        if not self.start_date:
            return PlanStatus.INACTIVE
        if (timezone.localdate() - self.start_date).days <= PLAN_DURATION_DAYS:
            return PlanStatus.ACTIVE
        else:
            return PlanStatus.COMPLETED

    def is_user_liked(self, user: AbstractUser) -> bool:
        """Проверяет, поставил ли пользователь лайк.

        Аргументы:
            user (settings.AUTH_USER_MODEL): пользователь

        Возвращает:
            bool: Поставил ли пользователь лайк
        """

        return self.liked_users.filter(id=user.id).exists()

    def short_description(self, max_chars: int = 100, max_lines: int = 5) -> str:
        """Возвращает обрезанное описание.

        Возвращает описание плана, обрезанное по количеству строк и символов.

        Аргументы:
            max_chars (int, optional): максимальное количество символов
            max_lines (int, optional): максимальное количество строк

        Возвращает:
            str: обрезанное описание.

        Примечание:
            Если описание было обрезано, в конце возвращаемого значения стоит многоточие.
        """

        if not self.description:
            return ""

        lines = self.description.splitlines()
        if len(lines) > max_lines:
            lines = lines[:max_lines]
        text = "\n".join(lines)

        if len(text) > max_chars:
            cut = text[:max_chars]
            last_good = max(cut.rfind(" "), cut.rfind("\n"))
            if last_good > 0:
                cut = cut[:last_good]
            return cut + "..."

        return text


class Group(models.Model):
    """Модель комплекса упражнений.

    Является частью плана, содержит упражнения.
    Выполняется в определённые дни недели.

    Поля/атрибуты:
        name (string): название
        plan (Plan): план
        monday (bool): выполняется по понедельникам
        tuesday (bool): выполняется по вторникам
        wednesday (bool): выполняется по средам
        thursday (bool): выполняется по четвергам
        friday (bool): выполняется по пятницам
        saturday (bool): выполняется по субботам
        sunday (bool): выполняется по воскресеньям

    Методы:
        clean(): проверяет отмечен ли хотя бы один день
        name_and_days(): возвращает имя комплекса и дни выполнения

    Примечание:
        Комплексы нужны для разделения упражнений на логические группы по дням недели.
            В одном плане может быть много комплексов.
        В каждом комплексе может быть много упражнений.
    """

    name = models.CharField(max_length=50, verbose_name="Название")
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="groups", verbose_name="План")
    monday = models.BooleanField(default=False, verbose_name="Пн")
    tuesday = models.BooleanField(default=False, verbose_name="Вт")
    wednesday = models.BooleanField(default=False, verbose_name="Ср")
    thursday = models.BooleanField(default=False, verbose_name="Чт")
    friday = models.BooleanField(default=False, verbose_name="Пт")
    saturday = models.BooleanField(default=False, verbose_name="Сб")
    sunday = models.BooleanField(default=False, verbose_name="Вс")

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        """Проверяет отмечен ли хотя бы один день.

        Исключения:
            ValidationError: когда не отмечен ни один день.
        """

        if not any(
            [
                self.monday,
                self.tuesday,
                self.wednesday,
                self.thursday,
                self.friday,
                self.saturday,
                self.sunday,
            ]
        ):
            raise ValidationError("Выберите хотя бы один день недели")

    def name_and_days(self) -> str:
        """Возвращает имя комплекса и дни выполнения.

        Метод выводит название комплекса и сокращённые
        названия дней недели, в которые этот комплекс выполняется.

        Возвращает:
            str: строка с названием комплекса и днями недели. Всё через пробел.
        """

        days = [self.name]
        if self.monday:
            days.append("Пн")
        if self.tuesday:
            days.append("Вт")
        if self.wednesday:
            days.append("Ср")
        if self.thursday:
            days.append("Чт")
        if self.friday:
            days.append("Пт")
        if self.saturday:
            days.append("Сб")
        if self.sunday:
            days.append("Вс")
        return " ".join(days)


class ExerciseUnit(models.TextChoices):
    """Меры измерения упражнений.

    REPS - повторения.
    SECS - секунды.
    MINS - минуты.

    Примечание:
            Вынесены в TextChoices так как имеют только 3 меры.
        Выбранные меры соответствуют текущим бизнес-требованиям.
    """

    REPS = "reps", "Повторения"
    SECS = "secs", "Секунды"
    MINS = "mins", "Минуты"


class Exercise(models.Model):
    """Модель упражнения.

    Является составной частью комплекса упражнений.

    Поля/атрибуты:
        name (string): название
        unit (ExerciseUnit): мера упражнения
        base_value (int): базовое значение
        group (Group): комплекс
        progress (int): процент увеличения нагрузки

    Методы:
        get_unit(): возвращает базовое значение и меру измерения упражнения в правильном склонении
        quantity(): возвращает количество выполненения упражнения в определённый день плана

    Примечание:
        В одном плане может быть много комплексов.
        В каждом комплексе может быть много упражнений.
    """

    name = models.CharField(max_length=50, verbose_name="Название")
    unit = models.CharField(
        max_length=4,
        choices=ExerciseUnit,
        default=ExerciseUnit.REPS,
        verbose_name="Мера упражнения",
    )
    base_value = models.IntegerField(
        verbose_name="Базовое значение",
        help_text="Стартовое значение для первого дня плана",
        validators=[MinValueValidator(1), MaxValueValidator(10000)],
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name="exercises",
        verbose_name="Комплекс",
    )
    progress = models.IntegerField(
        verbose_name="Процент увеличения нагрузки",
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    def __str__(self) -> str:
        return self.name

    def get_unit(self) -> str:
        """Возвращает базовое значение и меру измерения упражнения в правильном склонении.

        Возвращает:
            str: базовое значение и мера измерения
        """
        from workouts.services import format_unit

        return format_unit(self)

    def quantity(self, day: int) -> int:
        """Возвращает количество выполнения упражнения в определённый день плана.

        Подробное описание логики (если нужно).

        Аргументы:
            day (int): количество дней, прошедших с даты активации плана.
            0 — день активации (базовая нагрузка), 28 — последний день плана.

        Возвращает:
            int: округлённое значение количества выполнения упражнения

        Примечание:
            Не учитывает день недели. Прогрессия считается по календарным дням с момента активации,
            а не по количеству фактических тренировок. Округление — round (banker's rounding, стандарт Python)
        """

        return round(self.base_value * (1 + (self.progress / 100) * day))


class LogStatus(models.TextChoices):
    """Статусы выполнения тренировок.

    DONE - все упражнения выполнены.
    PARTIAL - часть упражнений выполнена.
    UNDONE - ни одно упражнение не выполнено.
    REST - запланированный день отдыха.

    Примечание:
            Вынесены в TextChoices так как имеют только 4 статуса.
        Выбранные статусы соответствуют текущим бизнес-требованиям.
    """

    DONE = "done", "Выполнено"
    PARTIAL = "partial", "Частично"
    UNDONE = "undone", "Не выполнено"
    REST = "rest", "Отдых"


class Log(models.Model):
    """Модель записи о статусе выполнения тренировки определённого пользователя в определённый день.

    Поля/атрибуты:
        user (settings.AUTH_USER_MODEL): пользователь
        date (date): дата
        status (LogStatus): статус

    Примечание:
        Требуется для построения календаря активности пользователя.
        Запись о статусе выполнения тренировки связана только с моделью пользователя.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="logs",
        verbose_name="Пользователь",
    )
    date = models.DateField(verbose_name="Дата")
    status = models.CharField(
        help_text="Устанавливается пользователем",
        max_length=20,
        choices=LogStatus,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "date"],
                name="unique_user_date_log",
            )
        ]

    def __str__(self) -> str:
        return f"{self.date} - {self.status}"
