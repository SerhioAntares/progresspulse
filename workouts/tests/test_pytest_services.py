import pytest
from django.core.cache import cache
from django.db import connection
from django.test.utils import CaptureQueriesContext

from workouts.services import get_today_workout_cached, get_user_plans_cached, plans_cache_key, today_cache_key
from workouts.tests.factories import ExerciseFactory, GroupFactory, PlanFactory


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


@pytest.mark.django_db
def test_get_today_workout_cached_returns_data(user):
    data = get_today_workout_cached(user)
    assert "has_log" in data
    assert "exercises" in data
    assert isinstance(data["has_log"], bool)
    assert isinstance(data["exercises"], list)


@pytest.mark.django_db
def test_get_today_workout_cached_uses_cache(user):
    get_today_workout_cached(user)

    with CaptureQueriesContext(connection) as ctx:
        get_today_workout_cached(user)
        assert len(ctx.captured_queries) == 0


@pytest.mark.django_db
def test_today_cache_invalidated_on_plan_save(user):
    plan = PlanFactory(user=user)
    get_today_workout_cached(user)
    assert cache.get(today_cache_key(user.id)) is not None

    plan.save()

    assert cache.get(today_cache_key(user.id)) is None


@pytest.mark.django_db
def test_today_cache_invalidated_on_plan_delete(user):
    plan = PlanFactory(user=user)
    get_today_workout_cached(user)
    assert cache.get(today_cache_key(user.id)) is not None

    plan.delete()

    assert cache.get(today_cache_key(user.id)) is None


@pytest.mark.django_db
def test_today_cache_invalidated_on_group_save(user, plan):
    group = GroupFactory(plan=plan)
    get_today_workout_cached(user)
    assert cache.get(today_cache_key(user.id)) is not None

    group.save()

    assert cache.get(today_cache_key(user.id)) is None


@pytest.mark.django_db
def test_today_cache_invalidated_on_exercise_save(user, plan):
    group = GroupFactory(plan=plan)
    exercise = ExerciseFactory(group=group)
    get_today_workout_cached(user)
    assert cache.get(today_cache_key(user.id)) is not None

    exercise.save()

    assert cache.get(today_cache_key(user.id)) is None
