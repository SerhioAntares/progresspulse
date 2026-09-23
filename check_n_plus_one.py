import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'progresspulse.settings')
django.setup()

from django.db import connection, reset_queries
from workouts.models import Plan
from workouts.services import ex_for_day
from django.contrib.auth import get_user_model


def count_queries(label, func):
    reset_queries()
    func()
    print(f"{label}: {len(connection.queries)} queries")


# 1. ex_for_day с prefetch (проверка plan_detail)
plan = Plan.objects.prefetch_related('groups__exercises').first()
def scenario_plan_detail():
    for w in range(5):
        for day in range(7):
            ex_for_day(plan, day + 7 * w, day + 7 * w)
count_queries("plan_detail (ex_for_day с prefetch)", scenario_plan_detail)


# 2. copy_plan (проверка копирования)
original = Plan.objects.first()
def scenario_copy_plan():
    new_plan = Plan.objects.create(
        name='Test Copy', description='test',
        user=original.user, progress=original.progress,
    )
    for original_group in original.groups.all():
        new_group = new_plan.groups.create(name=original_group.name)
        for original_exercise in original_group.exercises.all():
            new_group.exercises.create(
                name=original_exercise.name,
                unit=original_exercise.unit,
                base_value=original_exercise.base_value,
                progress=original_exercise.progress,
            )
    new_plan.delete()

count_queries("copy_plan (без prefetch)", scenario_copy_plan)


# 3. copy_plan с prefetch (как должно быть)
def scenario_copy_plan_optimized():
    original = Plan.objects.prefetch_related('groups__exercises').get(pk=original_id)
    new_plan = Plan.objects.create(
        name='Test Copy 2', description='test',
        user=original.user, progress=original.progress,
    )
    for original_group in original.groups.all():
        new_group = new_plan.groups.create(name=original_group.name)
        for original_exercise in original_group.exercises.all():
            new_group.exercises.create(
                name=original_exercise.name,
                unit=original_exercise.unit,
                base_value=original_exercise.base_value,
                progress=original_exercise.progress,
            )
    new_plan.delete()

original_id = original.id
count_queries("copy_plan (с prefetch)", scenario_copy_plan_optimized)