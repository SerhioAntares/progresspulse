from datetime import timedelta
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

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
        Log.objects.filter(user=user, date=timezone.localdate()).delete()
        response = client_logged_in.get("/api/today/")
        assert response.status_code == 200
        assert response.json()["has_log"] is False
    finally:
        cache.delete(today_cache_key(user.id))


@pytest.mark.django_db
def test_token_obtain_valid_credentials(api_client, user):
    response = api_client.post("/api/token/", {"username": user.username, "password": "testpass123"}, format="json")
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_token_obtain_wrong_password(api_client, user):
    response = api_client.post("/api/token/", {"username": user.username, "password": "wrong"}, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_token_obtain_inactive_user(api_client, user):
    user.is_active = False
    user.save()
    response = api_client.post("/api/token/", {"username": user.username, "password": "testpass123"}, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_token_refresh_valid(api_client, user):
    refresh = str(RefreshToken.for_user(user))
    response = api_client.post("/api/token/refresh/", {"refresh": refresh}, format="json")
    assert response.status_code == 200
    assert "access" in response.data


@pytest.mark.django_db
def test_token_refresh_garbage(api_client, user):
    response = api_client.post("/api/token/refresh/", {"refresh": "garbage"}, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_token_verify_valid_access(api_client, user):
    token = str(RefreshToken.for_user(user).access_token)
    response = api_client.post("/api/token/verify/", {"token": token}, format="json")
    assert response.status_code == 200


@pytest.mark.django_db
def test_token_verify_garbage(api_client, user):
    response = api_client.post("/api/token/verify/", {"token": "garbage"}, format="json")
    assert response.status_code == 401


@pytest.mark.django_db
def test_protected_endpoint_with_valid_token(api_client, user):
    token = str(RefreshToken.for_user(user).access_token)
    response = api_client.get("/api/plans/", HTTP_AUTHORIZATION=f"Bearer {token}")
    assert response.status_code == 200


@pytest.mark.django_db
def test_protected_endpoint_with_garbage_token(api_client, user):
    response = api_client.get("/api/plans/", HTTP_AUTHORIZATION="Bearer garbage")
    assert response.status_code == 401


@pytest.mark.django_db
def test_protected_endpoint_with_expired_token(api_client, user):
    token = RefreshToken.for_user(user).access_token
    token.set_exp(lifetime=timedelta(seconds=-1))
    response = api_client.get("/api/plans/", HTTP_AUTHORIZATION=f"Bearer {token}")
    assert response.status_code == 401


@pytest.mark.django_db
def test_token_throttle_blocks_after_limit(api_client, user):
    cache.clear()
    for _ in range(5):
        response = api_client.post("/api/token/", {"username": user.username, "password": "wrong"}, format="json")
        assert response.status_code == 401
    response = api_client.post("/api/token/", {"username": user.username, "password": "wrong"}, format="json")
    assert response.status_code == 429


@pytest.mark.django_db
def test_healthcheck_success(api_client):
    response = api_client.get("/api/health/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "ok"
    assert response.json()["cache"] == "ok"


@patch("workouts.views_api.connection.cursor")
@pytest.mark.django_db
def test_healthcheck_db_failure(mock_cursor, api_client):
    mock_cursor.side_effect = Exception("DB is down")
    response = api_client.get("/api/health/")
    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert "error" in response.json()["database"]
    assert response.json()["cache"] == "ok"
