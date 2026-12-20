"""Сервисный слой для бизнес-логики приложения workouts.

Содержит функции-сервисы, которые вынесены из моделей
для соблюдения принципа единственной ответственности (SRP).
"""

from django.core.cache import cache
from django.db.models import BooleanField, Count, Exists, OuterRef, Value
from django.utils import timezone

from workouts.constants import WEEKDAYS_EN
from workouts.models import Exercise, ExerciseUnit, Log, Plan, PlanStatus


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
        ExerciseUnit.REPS: "п",
        ExerciseUnit.SECS: "с",
        ExerciseUnit.MINS: "м",
    }
    for group in plan.groups.all():
        if not getattr(group, WEEKDAYS_EN[day_of_week % 7]):
            for ex in group.exercises.all():
                result[ex.name, ex.id] = None  # Ключ - кортеж (название, id) для уникальности
        else:
            for ex in group.exercises.all():
                result[ex.name, ex.id] = str(ex.quantity(day)) + unit_labels[ex.unit]
    return result


def format_unit(exercise: Exercise) -> str:
    """Возвращает базовое значение и меру измерения упражнения в правильном склонении.

    Возвращает:
        str: базовое значение и мера измерения
    """
    units = {
        ExerciseUnit.REPS: {
            "one": "Повторение",
            "few": "Повторения",
            "many": "Повторений",
        },
        ExerciseUnit.SECS: {
            "one": "Секунда",
            "few": "Секунды",
            "many": "Секунд",
        },
        ExerciseUnit.MINS: {
            "one": "Минута",
            "few": "Минуты",
            "many": "Минут",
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


def get_top_plans_queryset(user_liked_expr):
    return (
        Plan.objects.filter(is_public=True)
        .select_related("user")
        .annotate(
            likes_count=Count("liked_users", distinct=True),
            exercises_count=Count("groups__exercises", distinct=True),
            groups_count=Count("groups", distinct=True),
            user_liked=user_liked_expr,
        )
        .prefetch_related("groups__exercises")
        .order_by("-likes_count")
    )


def get_top_plans_cached() -> list:
    """Возвращает все публичные планы, отсортированные по лайкам (кэш с TTL 5 минут).

    Возвращает:
        list[Plan] — все публичные планы
    """
    cache_key = "top:all"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    public_plans = list(get_top_plans_queryset(Value(False, output_field=BooleanField())))
    cache.set(cache_key, public_plans, timeout=300)
    return public_plans


def plans_cache_key(user_id):
    """Формирует ключ кэша для списка планов пользователя."""
    return f"plans:user:{user_id}:html"


def get_user_plans_cached(user):
    """Список планов пользователя (кэш 1 час с явной инвалидацией)."""
    cache_key = plans_cache_key(user.id)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    plans = list(
        Plan.objects.filter(user=user)
        .annotate(
            likes_count=Count("liked_users", distinct=True),
            exercises_count=Count("groups__exercises", distinct=True),
            groups_count=Count("groups", distinct=True),
            user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=user.id)),
        )
        .prefetch_related("groups__exercises")
    )
    order = {PlanStatus.ACTIVE: 1, PlanStatus.INACTIVE: 2, PlanStatus.COMPLETED: 3}
    plans.sort(key=lambda x: (order[x.status], x.name))
    cache.set(cache_key, plans, timeout=3600)
    return plans


def today_cache_key(user_id):
    """Формирует ключ кэша для тренировки на сегодня."""
    return f"today:user:{user_id}:{timezone.localdate().isoformat()}"


def get_today_workout_cached(user):
    """Тренировка на сегодня (кэш 1 час, ключ с датой)."""
    cache_key = today_cache_key(user.id)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    today = timezone.localdate()
    plans = user.plans.prefetch_related("groups__exercises")
    ex_to_do = []
    for plan in plans:
        if plan.status == PlanStatus.ACTIVE:
            for ex, value in ex_for_day(plan, (today - plan.start_date).days, today.weekday()).items():
                if value is not None:
                    ex_to_do.append({"name": ex[0], "value": value})
    has_log = Log.objects.filter(user=user, date=today).exists()
    data = {"has_log": has_log, "exercises": ex_to_do}
    cache.set(cache_key, data, timeout=3600)
    return data


def is_redis_available():
    """Проверяет, доступен ли Redis, и если нет, возвращает ошибку."""
    availability = True
    error = None
    try:
        cache.set("healthcheck", "ok", 5)
        if cache.get("healthcheck") != "ok":
            availability = False
            raise Exception("Cache return wrong value")
    except Exception as e:
        error = e
    return (availability, error)
