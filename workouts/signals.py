"""Signals для инвалидации кэша."""

from django.core.cache import cache
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver
from django.utils import timezone

from workouts.models import Exercise, Group, Log, Plan
from workouts.services import plans_cache_key, today_cache_key


@receiver([post_save, post_delete], sender=Plan)
def invalidate_plans_cache(sender, instance, **kwargs):
    """Удаляет кэш списка планов владельца и списка
    упражнений на сегодня при save/delete плана."""
    cache.delete(plans_cache_key(instance.user_id))
    cache.delete(today_cache_key(instance.user_id))


@receiver(m2m_changed, sender=Plan.liked_users.through)
def invalidate_plans_cache_on_like(sender, instance, action, **kwargs):
    """Удаляет кэш списка планов владельца при лайке/снятии."""
    if action not in ("post_add", "post_remove"):
        return
    cache.delete(plans_cache_key(instance.user_id))


@receiver([post_save, post_delete], sender=Group)
def invalidate_group_cache(sender, instance, **kwargs):
    """Удаляет кэш списка упражнений на сегодня при save/delete комплекса."""
    try:
        user_id = instance.plan.user_id
    except (Plan.DoesNotExist, AttributeError):
        return
    cache.delete(today_cache_key(user_id))


@receiver([post_save, post_delete], sender=Exercise)
def invalidate_exercise_cache(sender, instance, **kwargs):
    """Удаляет кэш списка упражнений на сегодня при save/delete упражнения."""
    try:
        user_id = instance.group.plan.user_id
    except (Group.DoesNotExist, Plan.DoesNotExist, AttributeError):
        return
    cache.delete(today_cache_key(user_id))


@receiver([post_save, post_delete], sender=Log)
def invalidate_today_cache_on_log_change(sender, instance, **kwargs):
    """Инвалидирует кэш тренировки на сегодня, если изменён
    или удалён лог пользователя за сегодняшний день."""
    if instance.date == timezone.localdate():
        cache.delete(today_cache_key(instance.user_id))
