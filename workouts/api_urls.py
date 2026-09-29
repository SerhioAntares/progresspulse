"""URL-маршруты для API."""
from django.urls import path
from workouts.views_api import PlanViewSet, LogCreateView
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'plans', PlanViewSet, basename='plan')

urlpatterns = [
    path('logs/', LogCreateView.as_view(), name='log-create'),
] + router.urls
