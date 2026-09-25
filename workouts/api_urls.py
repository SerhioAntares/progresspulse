"""URL-маршруты для API."""
from django.urls import path
from workouts.views_api import PlanDetailView

urlpatterns = [
    path('plans/<int:pk>/', PlanDetailView.as_view(), name='plan-detail'),
]