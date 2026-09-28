from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from workouts.models import Plan
from workouts.serializers import PlanDetailSerializer, PlanListSerializer
from django.db.models import Count, Exists, OuterRef, Q, Value, BooleanField
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from datetime import date
from drf_spectacular.utils import extend_schema

class PlanViewSet(ReadOnlyModelViewSet):

    def get_serializer_class(self):
        if self.action == 'list':
            return PlanListSerializer
        else:
            return PlanDetailSerializer

    def get_permissions(self):
        if self.action == 'retrieve':
            return [IsAuthenticatedOrReadOnly()]
        return [IsAuthenticated()]

    @extend_schema(request=None, responses=PlanDetailSerializer)
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def activate(self, request, pk=None):
        plan = self.get_object()
        plan.start_date = date.today()
        plan.save()
        return Response(PlanDetailSerializer(plan).data)
    
    def get_queryset(self):
        user = self.request.user
        if self.action == 'list':
            return Plan.objects.filter(user=user).annotate(
                amount_of_likes=Count('liked_users', distinct=True),
                is_user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef('pk'), user_id=user.id))
            ).select_related('user')
        elif self.action == 'retrieve':
            if user.is_authenticated:
                visibility_filter = Q(is_public=True) | Q(user=user)
                is_user_liked = Exists(Plan.liked_users.through.objects.filter(plan=OuterRef('pk'), user_id=user.id))
            else:
                visibility_filter = Q(is_public=True)
                is_user_liked = Value(False, output_field=BooleanField())
            return Plan.objects.filter(visibility_filter).annotate(
                amount_of_likes=Count('liked_users', distinct=True),
                is_user_liked=is_user_liked
            ).prefetch_related('groups__exercises').select_related('user')
        elif self.action == 'activate':
            is_user_liked = Exists(Plan.liked_users.through.objects.filter(plan=OuterRef('pk'), user_id=user.id))
            return Plan.objects.filter(user=user).annotate(
                amount_of_likes=Count('liked_users', distinct=True),
                is_user_liked=is_user_liked
            ).prefetch_related('groups__exercises').select_related('user')
