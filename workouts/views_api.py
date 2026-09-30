from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework import status
from workouts.models import Plan, Log, PlanStatus
from workouts.serializers import PlanDetailSerializer, PlanListSerializer, LogStatusInputSerializer, LogSerializer, TodaySerializer
from django.db.models import Count, Exists, OuterRef, Q, Value, BooleanField
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from datetime import date
from drf_spectacular.utils import extend_schema
from workouts.services import ex_for_day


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

class LogCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=LogStatusInputSerializer, responses=LogSerializer)
    def post(self, request):
        serializer = LogStatusInputSerializer(data = request.data)
        if serializer.is_valid():
            new_status = serializer.validated_data['status']
            log_info = Log.objects.update_or_create(user = request.user, date = date.today(), defaults={'status' : new_status})
            if log_info[1]:
                return Response(LogSerializer(log_info[0]).data, status = status.HTTP_201_CREATED)
            else:
                return Response(LogSerializer(log_info[0]).data, status = status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TodayWorkoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=TodaySerializer)
    def get(self, request):
        today = date.today()
        plans = request.user.plans.prefetch_related('groups__exercises')
        ex_to_do = []
        for plan in plans:
            if plan.status == PlanStatus.ACTIVE:
                for ex, value in ex_for_day(plan, (today - plan.start_date).days, today.weekday()).items():
                    if value is not None:
                        ex_to_do.append({'name': ex[0], 'value': value})
        has_log = Log.objects.filter(user=request.user, date=today).exists()
        data = {'has_log': has_log, 'exercises': ex_to_do}
        return Response(TodaySerializer(instance=data).data)

