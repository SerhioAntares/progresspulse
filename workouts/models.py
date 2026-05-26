from django.db import models
from datetime import date
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator

class Plan(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='plans', verbose_name='Создатель плана')
    progress = models.IntegerField(verbose_name='Процент ежедневного увеличения нагрузки')
    is_public = models.BooleanField(verbose_name='Опубликован')
    liked_users = models.ManyToManyField('auth.User', blank=True, related_name='liked_plans', verbose_name='Лайкнувшие пользователи')
    start_date = models.DateField(null=True, blank=True, verbose_name="Дата старта плана")
    number_of_groups = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(14)], verbose_name='Количество комплексов')

    def __str__(self):
        return self.name
    
    def total_exercises(self):
        total = 0
        for group in self.groups.all():
            total += group.exercises.count()
        return total
    
    def status(self):
        if not self.start_date:
            return 'inactive'
        if (date.today() - self.start_date).days <= 28:
            return 'active'
        else:
            return 'completed'
        
    def ex_for_day(self, day):
        result = {}
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for group in self.groups.all():
            if not getattr(group, weekdays[day % 7]):
                for ex in group.exercises.all():
                    result[ex.name] = '-'
            else:
                for ex in group.exercises.all():
                    if ex.unit == 'reps':
                        unit = 'п'
                    elif ex.unit == 'secs':
                        unit = 'с'
                    elif ex.unit == 'mins':
                        unit = 'м'
                    result[ex.name] = str(ex.quantity(day)) + unit
        return result
    
    def total_likes(self):
        return self.liked_users.count()
    
    def user_liked(self, user):
        return self.liked_users.filter(id=user.id).exists()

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

class Exercise(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    UNIT_CHOICES = [
        ('reps', 'Повторения'),
        ('secs', 'Секунды'),
        ('mins', 'Минуты'),
    ]
    unit = models.CharField(max_length=4, choices=UNIT_CHOICES, default='reps', verbose_name='Мера упражнения')
    base_value = models.IntegerField(verbose_name='Базовое значение')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='exercises', verbose_name='Комплекс')
    progress = models.IntegerField(verbose_name='Процент ежедневного увеличения нагрузки')

    def __str__(self):
        return self.name
    
    def get_unit(self):
        num = self.base_value
        unit = self.unit
        last_digit = num % 10

        if num in [11, 12, 13, 14]:
            if unit == 'reps':
                return f'{num} Повторений'
            if unit == 'secs':
                return f'{num} Секунд'
            if unit == 'mins':
                return f'{num} Минут'
        
        if last_digit in [2, 3, 4]:
            if unit == 'reps':
                return f'{num} Повторения'
            if unit == 'secs':
                return f'{num} Секунды'
            if unit == 'mins':
                return f'{num} Минуты'
            
        if num == 1:
            if unit == 'reps':
                return f'{num} Повторение'
            if unit == 'secs':
                return f'{num} Секунда'
            if unit == 'mins':
                return f'{num} Минута'
        
        else:
            if unit == 'reps':
                return f'{num} Повторений'
            if unit == 'secs':
                return f'{num} Секунд'
            if unit == 'mins':
                return f'{num} Минут'
            
    def quantity(self, day):
        return round(self.base_value * (1 + (self.progress / 100) * day))

class Log(models.Model):
    STATUS_CHOICES = [
    ('done', 'Выполнено'),
    ('partial', 'Частично'),
    ('undone', 'Не выполнено'),
    ('rest', 'Отдых'),
]
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='logs', verbose_name='Пользователь')
    date = models.DateField(verbose_name='Дата')
    status = models.CharField(max_length=7, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.date} - {self.status}"
