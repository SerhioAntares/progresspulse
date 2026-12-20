"""Фабрики тестовых объектов для pytest + factory_boy."""

from datetime import timedelta

import factory
from django.contrib.auth import get_user_model
from django.utils import timezone

from workouts.models import Exercise, ExerciseUnit, Group, Log, LogStatus, Plan

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "testpass123")


class PlanFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Plan

    name = factory.Sequence(lambda n: f"Plan {n}")
    user = factory.SubFactory(UserFactory)
    description = "Тестовое описание плана"
    progress = 10


class GroupFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Group

    name = factory.Sequence(lambda n: f"Group {n}")
    plan = factory.SubFactory(PlanFactory)
    monday = True


class ExerciseFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Exercise

    name = factory.Sequence(lambda n: f"Exercise {n}")
    group = factory.SubFactory(GroupFactory)
    unit = ExerciseUnit.REPS
    base_value = 10
    progress = 5


class LogFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Log

    user = factory.SubFactory(UserFactory)
    status = LogStatus.DONE
    date = factory.Sequence(lambda n: timezone.localdate() - timedelta(days=n))
