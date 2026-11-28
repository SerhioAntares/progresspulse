"""URL-маршруты для API."""

from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from workouts.views_api import (
    ActivityCalendarView,
    CustomTokenObtainPairView,
    HealthCheckView,
    LogCreateView,
    PlanViewSet,
    TodayWorkoutView,
)

router = DefaultRouter()
router.register(r"plans", PlanViewSet, basename="plan")

urlpatterns = [
    path("logs/", LogCreateView.as_view(), name="log-create"),
    path("today/", TodayWorkoutView.as_view(), name="today-workout"),
    path("activity-calendar/", ActivityCalendarView.as_view(), name="activity-calendar"),
    # API JWT
    path("token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    # Healthcheck
    path("health/", HealthCheckView.as_view(), name="healthcheck"),
] + router.urls
