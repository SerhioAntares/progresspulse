from django.db import models
from datetime import date
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from enum import Enum
from workouts.constants import MONTHS_EN

class PlanStatus(Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    COMPLETED = 'completed'

class Plan(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='plans', verbose_name='Создатель плана', db_index=True)
    progress = models.IntegerField(verbose_name='Процент ежедневного увеличения нагрузки', validators=[MinValueValidator(0), MaxValueValidator(100)])
    is_public = models.BooleanField(verbose_name='Опубликован')
    liked_users = models.ManyToManyField('auth.User', blank=True, related_name='liked_plans', verbose_name='Лайкнувшие пользователи')
    start_date = models.DateField(null=True, blank=True, verbose_name="Дата старта плана")

    def __str__(self):
        return self.name
    
    def total_exercises(self):
        total = 0
        for group in self.groups.all():
            total += group.exercises.count()
        return total
    
    def status(self):
        if not self.start_date:
            return PlanStatus.INACTIVE
        if (date.today() - self.start_date).days <= 28:
            return PlanStatus.ACTIVE
        else:
            return PlanStatus.COMPLETED
        
    def ex_for_day(self, day, day_of_week=0):
            result = {}
            for group in self.groups.all():
                if not getattr(group, MONTHS_EN[day_of_week % 7]):
                    for ex in group.exercises.all():
                        result[ex.name, ex.id] = None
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
    
    def total_likes(self):
        return self.liked_users.count()
    
    def is_user_liked(self, user):
        return self.liked_users.filter(id=user.id).exists()
    
    def likes_counter(self, user):
        if self.is_user_liked(user):
            likes_counter = '❤️ '
        else:
            likes_counter = '♡ '
        return likes_counter + str(self.total_likes())

class Group(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name='groups', verbose_name='План')
    monday = models.BooleanField(default=False, verbose_name='Пн')
    tuesday = models.BooleanField(default=False, verbose_name='Вт')
    wednesday = models.BooleanField(default=False, verbose_name='Ср')
    thursday = models.BooleanField(default=False, verbose_name='Чт')
    friday = models.BooleanField(default=False, verbose_name='Пт')
    saturday = models.BooleanField(default=False, verbose_name='Сб')
    sunday = models.BooleanField(default=False, verbose_name='Вс')

    def __str__(self):
        return self.name
    
    def clean(self):
        if not any([self.monday, self.tuesday, self.wednesday, self.thursday, self.friday, self.saturday, self.sunday]):
            raise ValidationError('Выберите хотя бы один день недели')
        
    def name_and_days(self):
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
    REPS = 'reps'
    SECS = 'secs'
    MINS = 'mins'

class Exercise(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    UNIT_CHOICES = [
        (ExerciseUnit.REPS.value, 'Повторения'),
        (ExerciseUnit.SECS.value, 'Секунды'),
        (ExerciseUnit.MINS.value, 'Минуты'),
    ]
    unit = models.CharField(max_length=4, choices=UNIT_CHOICES, default=ExerciseUnit.REPS.value, verbose_name='Мера упражнения')
    base_value = models.IntegerField(verbose_name='Базовое значение', validators=[MinValueValidator(1), MaxValueValidator(10000)])
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='exercises', verbose_name='Комплекс')
    progress = models.IntegerField(verbose_name='Процент увеличения нагрузки', validators=[MinValueValidator(0), MaxValueValidator(100)])

    def __str__(self):
        return self.name
    
    def get_unit(self):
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
            
    def quantity(self, day):
        return round(self.base_value * (1 + (self.progress / 100) * day))

class LogStatus(Enum):
    DONE = 'done'
    PARTIAL = 'partial'
    UNDONE = 'undone'
    REST = 'rest'

class Log(models.Model):
    STATUS_CHOICES = [
    (LogStatus.DONE.value, 'Выполнено'),
    (LogStatus.PARTIAL.value, 'Частично'),
    (LogStatus.UNDONE.value, 'Не выполнено'),
    (LogStatus.REST.value, 'Отдых'),
]
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='logs', verbose_name='Пользователь', db_index=True)
    date = models.DateField(verbose_name='Дата', db_index=True)
    status = models.CharField(max_length=7, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.date} - {self.status}"
