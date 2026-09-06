"""Модели данных для приложения workouts.

Содержит основные модели Plan, Group, Exercise и Log, 
и дополнительные Enum классы PlanStatus, ExerciseUnit и LogStatus.
Приложение позволяет пользователям создавать планы тренировок, 
отслеживать прогресс и видеть активность в календаре.
"""

from django.db import models
from datetime import date
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from enum import Enum
from workouts.constants import WEEKDAYS_EN, PLAN_DURATION_DAYS

class PlanStatus(Enum):
    """Статусы тренировочных планов.
    
    ACTIVE - план активирован, пользователь выполняет тренировки.
    INACTIVE - план создан, но ещё не активирован.
    COMPLETED - прошло 28 дней с активации, план автоматически завершён.
    
    Примечание:
	    Вынесены в Enum так как имеют только 3 состояния.
        Выбранные статусы соответствуют текущим бизнес-требованиям.
    """

    ACTIVE = 'active'
    INACTIVE = 'inactive'
    COMPLETED = 'completed'

class Plan(models.Model):
    """Модель тренировочного плана пользователя.

    Основная сущность приложения. Содержит комплексы упражнений,
    которые выполняются в определённые дни недели.

    Поля/атрибуты:
        name (string): название
        description (string): описание
        user (auth.User): владелец
        progress (int): процент ежедневного увеличения нагрузки
        is_public (bool): опубликован ли план
        liked_users (auth.User): пользователи поставившие лайк
        start_date (date): дата активации плана

    Методы:
        total_exercises(): возвращает количество упражнений в плане
        status(): возвращает статус плана (PlanStatus)
        ex_for_day(): возвращает упражнения для конкретного дня
        total_likes(): возвращает общее количество лайков
        is_user_liked(): проверяет, поставил ли пользователь лайк
        likes_counter(): возвращает строку со счётчиком лайков
        short_description(): возвращает обрезанное описание

    Примечание:
	    В одном плане может быть много комплексов.
        В каждом комплексе может быть много упражнений.
    """

    name = models.CharField(max_length=50, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='plans', verbose_name='Создатель плана', db_index=True)
    progress = models.IntegerField(
        verbose_name='Процент ежедневного увеличения нагрузки', 
        help_text='Определяет, на сколько процентов будет увеличиваться нагрузка каждый день тренировки.',
        validators=[MinValueValidator(0), MaxValueValidator(100)])
    is_public = models.BooleanField(verbose_name='Опубликован', default=False)
    liked_users = models.ManyToManyField('auth.User', blank=True, related_name='liked_plans', verbose_name='Лайкнувшие пользователи')
    start_date = models.DateField(null=True, blank=True, verbose_name="Дата старта плана")

    def __str__(self) -> str:
        return self.name
    
    def total_exercises(self) -> int:
        """Возвращает количество упражнений в плане.

        Подсчитывает количество упражнений во всех комплексах данного плана.
        Используется для указания в карточке плана.

        Возвращает:
            int: количество упражнений
        """

        total = 0
        for group in self.groups.all():
            total += group.exercises.count()
        return total
    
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
        if (date.today() - self.start_date).days <= PLAN_DURATION_DAYS:
            return PlanStatus.ACTIVE
        else:
            return PlanStatus.COMPLETED
        
    def ex_for_day(self, day: int, day_of_week: int = 0) -> dict:
        """Возвращает упражнения для конкретного дня.

        На основе порядкого номера дня в плане и дня недели
        определяет набор упражнений и количество их выполнения.

        Аргументы:
            day (int): Порядковый номер дня в плане
            day_of_week (int, optional): Номер дня недели (начиная с 0)

        Возвращает:
            dict: словарь, в котором ключом является список 
            из названия упражнения и его уникального идентификатора, 
            а значениями являются строки обозначающие количество
            и меру измерения упражнения.

        Примечание:
            WEEKDAYS_EN используется для маппинга дня недели на соответствующее поле модели Group.
        """

        result = {}
        for group in self.groups.all():
            if not getattr(group, WEEKDAYS_EN[day_of_week % 7]):
                for ex in group.exercises.all():
                    result[ex.name, ex.id] = None # Ключ - кортеж (название, id) для уникальности
            else:
                for ex in group.exercises.all():
                    if ex.unit == ExerciseUnit.REPS.value:
                        unit = 'п'
                    elif ex.unit == ExerciseUnit.SECS.value:
                        unit = 'с'
                    elif ex.unit == ExerciseUnit.MINS.value:
                        unit = 'м'
                    result[ex.name, ex.id] = str(ex.quantity(day)) + unit
        return result
    
    def total_likes(self) -> int:
        """Возвращает общее количество лайков.

        Возвращает:
            int: количество лайков.
        """

        return self.liked_users.count()
    
    def is_user_liked(self, user: User) -> bool:
        """Проверяет, поставил ли пользователь лайк.

        Аргументы:
            user (auth.User): пользователь

        Возвращает:
            bool: Поставил ли пользователь лайк
        """

        return self.liked_users.filter(id=user.id).exists()
    
    def likes_counter(self, user: User) -> str:
        """Возвращает строку со счётчиком лайков.

        Вспомогательный метод для шаблонов, который 
        объединяет проверку лайка и подсчёт количества.

        Аргументы:
            user (auth.User): пользователь

        Возвращает:
            str: строка с обозначением закрашенного сердечка, 
            если пользователь поставил лайк, незакаршенного, 
            если не поставил, и количеством лайков.
        """

        if self.is_user_liked(user):
            likes_counter = '❤️ '
        else:
            likes_counter = '♡ '
        return likes_counter + str(self.total_likes())
    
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
            return ''
        
        lines = self.description.splitlines()
        if len(lines) > max_lines:
            lines = lines[:max_lines]
        text = '\n'.join(lines)
        
        if len(text) > max_chars:
            cut = text[:max_chars]
            last_good = max(cut.rfind(' '), cut.rfind('\n'))
            if last_good > 0:
                cut = cut[:last_good]
            return cut + '...'
        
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

    name = models.CharField(max_length=50, verbose_name='Название')
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name='groups', verbose_name='План')
    monday = models.BooleanField(default=False, verbose_name='Пн')
    tuesday = models.BooleanField(default=False, verbose_name='Вт')
    wednesday = models.BooleanField(default=False, verbose_name='Ср')
    thursday = models.BooleanField(default=False, verbose_name='Чт')
    friday = models.BooleanField(default=False, verbose_name='Пт')
    saturday = models.BooleanField(default=False, verbose_name='Сб')
    sunday = models.BooleanField(default=False, verbose_name='Вс')

    def __str__(self) -> str:
        return self.name
    
    def clean(self) -> None:
        """Проверяет отмечен ли хотя бы один день.

        Исключения:
            ValidationError: когда не отмечен ни один день.
        """

        if not any([self.monday, self.tuesday, self.wednesday, self.thursday, self.friday, self.saturday, self.sunday]):
            raise ValidationError('Выберите хотя бы один день недели')
        
    def name_and_days(self) -> str:
        """Возвращает имя комплекса и дни выполнения.

        Метод выводит название комплекса и сокращённые
        названия дней недели, в которые этот комплекс выполняется.

        Возвращает:
            str: строка с названием комплекса и днями недели. Всё через пробел.
        """

        days = [self.name]
        if self.monday: days.append('Пн')
        if self.tuesday: days.append('Вт')
        if self.wednesday: days.append('Ср')
        if self.thursday: days.append('Чт')
        if self.friday: days.append('Пт')
        if self.saturday: days.append('Сб')
        if self.sunday: days.append('Вс')
        return ' '.join(days)

class ExerciseUnit(Enum):
    """Меры измерения упражнений.

    REPS - повторения.
    SECS - секунды.
    MINS - минуты.

    Примечание:
	    Вынесены в Enum так как имеют только 3 меры.
        Выбранные меры соответствуют текущим бизнес-требованиям.
    """

    REPS = 'reps'
    SECS = 'secs'
    MINS = 'mins'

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

    name = models.CharField(max_length=50, verbose_name='Название')
    UNIT_CHOICES = [
        (ExerciseUnit.REPS.value, 'Повторения'),
        (ExerciseUnit.SECS.value, 'Секунды'),
        (ExerciseUnit.MINS.value, 'Минуты'),
    ]
    unit = models.CharField(max_length=4, choices=UNIT_CHOICES, default=ExerciseUnit.REPS.value, verbose_name='Мера упражнения')
    base_value = models.IntegerField(
        verbose_name='Базовое значение', 
        help_text='Стартовое значение для первого дня плана',
        validators=[MinValueValidator(1), MaxValueValidator(10000)])
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='exercises', verbose_name='Комплекс')
    progress = models.IntegerField(verbose_name='Процент увеличения нагрузки', validators=[MinValueValidator(0), MaxValueValidator(100)])

    def __str__(self) -> str:
        return self.name
    
    def get_unit(self) -> str:
        """Возвращает базовое значение и меру измерения упражнения в правильном склонении.

        Возвращает:
            str: базовое значение и мера измерения
        """

        num = self.base_value
        unit = self.unit
        last_digit = num % 10

        if num in [11, 12, 13, 14]:
            if unit == ExerciseUnit.REPS.value:
                return f'{num} Повторений'
            if unit == ExerciseUnit.SECS.value:
                return f'{num} Секунд'
            if unit == ExerciseUnit.MINS.value:
                return f'{num} Минут'
        
        if last_digit in [2, 3, 4]:
            if unit == ExerciseUnit.REPS.value:
                return f'{num} Повторения'
            if unit == ExerciseUnit.SECS.value:
                return f'{num} Секунды'
            if unit == ExerciseUnit.MINS.value:
                return f'{num} Минуты'
            
        if last_digit == 1:
            if unit == ExerciseUnit.REPS.value:
                return f'{num} Повторение'
            if unit == ExerciseUnit.SECS.value:
                return f'{num} Секунда'
            if unit == ExerciseUnit.MINS.value:
                return f'{num} Минута'
        
        else:
            if unit == ExerciseUnit.REPS.value:
                return f'{num} Повторений'
            if unit == ExerciseUnit.SECS.value:
                return f'{num} Секунд'
            if unit == ExerciseUnit.MINS.value:
                return f'{num} Минут'
            
    def quantity(self, day: int) -> int:
        """Возвращает количество выполнения упражнения в определённый день плана.

        Подробное описание логики (если нужно).

        Аргументы:
            day (int): порядковый номер дня в плане. 
            Принимает значение от 1 до 28 включительно.

        Возвращает:
            int: округлённое значение количества выполнения упражнения

        Примечание:
            Не учитывает день недели.
        """

        return round(self.base_value * (1 + (self.progress / 100) * day))

class LogStatus(Enum):
    """Статусы выполнения тренировок.

    DONE - все упражнения выполнены.
    PARTIAL - часть упражнений выполнена.
    UNDONE - ни одно упражнение не выполнено.
    REST - запланированный день отдыха.

    Примечание:
	    Вынесены в Enum так как имеют только 4 статуса.
        Выбранные статусы соответствуют текущим бизнес-требованиям.
    """

    DONE = 'done'
    PARTIAL = 'partial'
    UNDONE = 'undone'
    REST = 'rest'

class Log(models.Model):
    """Модель записи о статусе выполнения тренировки определённого пользователя в определённый день.

    Поля/атрибуты:
        user (auth.User): пользователь
        date (date): дата
        status (LogStatus): статус

    Примечание:
        Требуется для построения календаря активности пользователя.
        Запись о статусе выполнения тренировки связана только с моделью пользователя.
    """

    STATUS_CHOICES = [
    (LogStatus.DONE.value, 'Выполнено'),
    (LogStatus.PARTIAL.value, 'Частично'),
    (LogStatus.UNDONE.value, 'Не выполнено'),
    (LogStatus.REST.value, 'Отдых'),
]
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='logs', verbose_name='Пользователь', db_index=True)
    date = models.DateField(verbose_name='Дата', db_index=True)
    status = models.CharField(
        help_text='Устанавливается пользователем',
        max_length=7, 
        choices=STATUS_CHOICES)

    def __str__(self) -> str:
        return f"{self.date} - {self.status}"
