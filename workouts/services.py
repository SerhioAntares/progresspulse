"""Сервисный слой для бизнес-логики приложения workouts.

Содержит функции-сервисы, которые вынесены из моделей
для соблюдения принципа единственной ответственности (SRP).
"""

from workouts.models import Plan, ExerciseUnit, Exercise
from django.contrib.auth.models import User
from workouts.constants import WEEKDAYS_EN

def ex_for_day(plan: Plan, day: int, day_of_week: int = 0) -> dict:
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
    unit_labels = {
        ExerciseUnit.REPS.value: 'п',
        ExerciseUnit.SECS.value: 'с',
        ExerciseUnit.MINS.value: 'м',
    }
    for group in plan.groups.all():
        if not getattr(group, WEEKDAYS_EN[day_of_week % 7]):
            for ex in group.exercises.all():
                result[ex.name, ex.id] = None # Ключ - кортеж (название, id) для уникальности
        else:
            for ex in group.exercises.all():
                result[ex.name, ex.id] = str(ex.quantity(day)) + unit_labels[ex.unit]
    return result

def likes_counter(plan: Plan, user: User) -> str:
    """Возвращает строку со счётчиком лайков.

    Вспомогательный метод для шаблонов, который 
    объединяет проверку лайка и подсчёт количества.

    Аргументы:
        user (auth.User): пользователь

    Возвращает:
        str: строка с обозначением закрашенного сердечка, 
        если пользователь поставил лайк, незакаршенного, 
        если не поставил, и количеством лайков.

    Исключения:
        ValueError: Если у плана нет аннотации 'user_liked' или 'likes_count'.
    """

    if not hasattr(plan, 'user_liked') or not hasattr(plan, 'likes_count'):
        raise ValueError("Plan must be annotated with 'user_liked' and 'likes_count'")

    if plan.user_liked:
        likes_counter = '❤️ '
    else:
        likes_counter = '♡ '
    return likes_counter + str(plan.likes_count)


def format_unit(exercise: Exercise) -> str:
    """Возвращает базовое значение и меру измерения упражнения в правильном склонении.

    Возвращает:
        str: базовое значение и мера измерения
    """
    units = {
        ExerciseUnit.REPS.value: {
            'one': 'Повторение',
            'few': 'Повторения',
            'many': 'Повторений',
        },
        ExerciseUnit.SECS.value: {
            'one': 'Секунда',
            'few': 'Секунды',
            'many': 'Секунд',
        },
        ExerciseUnit.MINS.value: {
            'one': 'Минута',
            'few': 'Минуты',
            'many': 'Минут',
        },
    }

    num = exercise.base_value
    unit = exercise.unit
    last_digit = num % 10

    if num in [11, 12, 13, 14]:
        return f"{num} {units[unit]['many']}"
    elif last_digit in [2, 3, 4]:
        return f"{num} {units[unit]['few']}"
    elif last_digit == 1:
        return f"{num} {units[unit]['one']}"
    else:
        return f"{num} {units[unit]['many']}"