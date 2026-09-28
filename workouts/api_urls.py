"""URL-маршруты для API."""
from django.urls import path
from workouts.views_api import PlanViewSet
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'plans', PlanViewSet, basename='plan')

urlpatterns = [
    
] + router.urls
