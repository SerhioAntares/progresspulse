"""Signals для инвалидации кэша."""

from django.core.cache import cache
from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

from workouts.models import Plan
from workouts.services import plans_cache_key


@receiver([post_save, post_delete], sender=Plan)
def invalidate_plans_cache(sender, instance, **kwargs):
    """Удаляет кэш списка планов владельца при save/delete плана."""
    cache.delete(plans_cache_key(instance.user_id))


@receiver(m2m_changed, sender=Plan.liked_users.through)
def invalidate_plans_cache_on_like(sender, instance, action, **kwargs):
    """Удаляет кэш списка планов владельца при лайке/снятии."""
    if action not in ("post_add", "post_remove"):
        return
    cache.delete(plans_cache_key(instance.user_id))
