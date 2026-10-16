import pytest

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
