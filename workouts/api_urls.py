"""URL-маршруты для API."""

from django.urls import path
from workouts.views_api import PlanViewSet, LogCreateView, TodayWorkoutView, ActivityCalendarView
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'plans', PlanViewSet, basename='plan')

urlpatterns = [
    path('logs/', LogCreateView.as_view(), name='log-create'),
    path('today/', TodayWorkoutView.as_view(), name='today-workout'), 
    path('activity-calendar/', ActivityCalendarView.as_view(), name='activity-calendar')
] + router.urls