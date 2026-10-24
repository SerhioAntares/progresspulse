import pytest
from django.core.cache import cache
from django.db import connection
from django.test.utils import CaptureQueriesContext

from workouts.services import get_user_plans_cached, plans_cache_key
from workouts.tests.factories import PlanFactory


@pytest.mark.django_db
def test_get_user_plans_cached_returns_annotated_plans(user):
    PlanFactory(user=user, name="Test Plan")
    plans = get_user_plans_cached(user)

    assert len(plans) == 1
    plan = plans[0]
    assert plan.name == "Test Plan"
    # Проверка annotate-полей
    assert hasattr(plan, "likes_count")
    assert hasattr(plan, "exercises_count")
    assert hasattr(plan, "groups_count")
    assert hasattr(plan, "user_liked")


@pytest.mark.django_db
def test_get_user_plans_cached_uses_cache(user):
    PlanFactory(user=user)
    get_user_plans_cached(user)

    with CaptureQueriesContext(connection) as ctx:
        get_user_plans_cached(user)
        assert len(ctx.captured_queries) == 0


@pytest.mark.django_db
def test_cache_invalidated_on_plan_save(user):
    plan = PlanFactory(user=user)
    get_user_plans_cached(user)
    assert cache.get(plans_cache_key(user.id)) is not None

    plan.save()

    assert cache.get(plans_cache_key(user.id)) is None


@pytest.mark.django_db
def test_cache_invalidated_on_plan_delete(user):
    plan = PlanFactory(user=user)
    get_user_plans_cached(user)
    assert cache.get(plans_cache_key(user.id)) is not None

    plan.delete()

    assert cache.get(plans_cache_key(user.id)) is None


@pytest.mark.django_db
def test_cache_invalidated_on_like(user, another_user):
    plan = PlanFactory(user=another_user)
    get_user_plans_cached(another_user)
    assert cache.get(plans_cache_key(another_user.id)) is not None

    plan.liked_users.add(user)

    assert cache.get(plans_cache_key(another_user.id)) is None
