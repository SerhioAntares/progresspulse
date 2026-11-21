from datetime import date

import pytest
from django.core.cache import cache

from workouts.models import Log
from workouts.services import today_cache_key
from workouts.tests.factories import PlanFactory


@pytest.mark.django_db
def test_plan_detail_api_returns_plan_for_owner(client_logged_in, plan):
    response = client_logged_in.get(f"/api/plans/{plan.id}/")
    assert response.status_code == 200
    assert response.json()["name"] == plan.name


@pytest.mark.django_db
def test_private_plan_hidden_from_other_users(client_logged_in, another_user):
    plan = PlanFactory(user=another_user)
    response = client_logged_in.get(f"/api/plans/{plan.id}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_creating_log_invalidates_today_cache(client_logged_in, user):
    cache.delete(today_cache_key(user.id))
    try:
        assert cache.get(today_cache_key(user.id)) is None
        response = client_logged_in.get("/api/today/")
        assert response.status_code == 200
        assert response.json()["has_log"] is False
        assert cache.get(today_cache_key(user.id)) is not None
        response = client_logged_in.post("/api/logs/", {"status": "done"})
        assert response.status_code == 201
        response = client_logged_in.get("/api/today/")
        assert response.status_code == 200
        assert response.json()["has_log"] is True
    finally:
        cache.delete(today_cache_key(user.id))


@pytest.mark.django_db
def test_deleting_log_invalidates_today_cache(client_logged_in, user):
    cache.delete(today_cache_key(user.id))
    try:
        response = client_logged_in.post("/api/logs/", {"status": "done"})
        assert response.status_code == 201
        response = client_logged_in.get("/api/today/")
        assert response.status_code == 200
        assert response.json()["has_log"] is True
        assert cache.get(today_cache_key(user.id)) is not None
        Log.objects.filter(user=user, date=date.today()).delete()
        response = client_logged_in.get("/api/today/")
        assert response.status_code == 200
        assert response.json()["has_log"] is False
    finally:
        cache.delete(today_cache_key(user.id))
