from datetime import timedelta

import pytest
from django.utils import timezone

from workouts.models import PlanStatus
from workouts.tests.factories import ExerciseFactory, PlanFactory


@pytest.mark.django_db
def test_plan_str_returns_name(user):
    plan = PlanFactory(user=user)
    assert str(plan) == plan.name


@pytest.mark.django_db
@pytest.mark.parametrize(
    "start_date, status",
    [
        (None, PlanStatus.INACTIVE),
        (timezone.localdate(), PlanStatus.ACTIVE),
        (timezone.localdate() - timedelta(days=28), PlanStatus.ACTIVE),
        (timezone.localdate() - timedelta(days=29), PlanStatus.COMPLETED),
    ],
)
def test_plan_status(start_date, status):
    plan = PlanFactory(start_date=start_date)
    assert plan.status == status


@pytest.mark.django_db
def test_exercise_quantity_grows_with_progression():
    exercise = ExerciseFactory(base_value=10, progress=10)
    assert exercise.quantity(0) == 10
    assert exercise.quantity(1) == 11
    assert exercise.quantity(10) == 20
    assert exercise.quantity(1) < exercise.quantity(5)
    assert exercise.quantity(5) < exercise.quantity(10)
    assert exercise.quantity(28) == 38


@pytest.mark.django_db
def test_exercise_quantity_not_grows_without_progression():
    exercise = ExerciseFactory(base_value=10, progress=0)
    for day in range(29):
        assert exercise.quantity(day) == exercise.base_value


@pytest.mark.django_db
def test_exercise_quantity_bankers_rounding():
    """Фиксирует banker's rounding как осознанное решение."""
    assert ExerciseFactory(base_value=10, progress=5).quantity(1) == 10  # 10.5 -> 10
    assert ExerciseFactory(base_value=10, progress=25).quantity(1) == 12  # 12.5 -> 12
