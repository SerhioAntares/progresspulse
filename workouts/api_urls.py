"""URL-маршруты для API."""
from django.urls import path
from workouts.views_api import PlanDetailView, PlanListView

urlpatterns = [
    path('plans/<int:pk>/', PlanDetailView.as_view(), name='plan-detail'),
    path('plans/', PlanListView.as_view(), name='plan-list'),
]