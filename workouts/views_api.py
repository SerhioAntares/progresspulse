"""Вьюхи для API."""

from calendar import Calendar
from datetime import date

from django.conf import settings
from django.db import connection
from django.db.models import BooleanField, Count, Exists, OuterRef, Q, Value
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework_simplejwt.views import TokenObtainPairView

from workouts.models import Log, Plan
from workouts.serializers import (
    ActivityCalendarSerializer,
    ActivityQuerySerializer,
    LogSerializer,
    LogStatusInputSerializer,
    PlanDetailSerializer,
    PlanListSerializer,
    TodaySerializer,
)
from workouts.services import get_today_workout_cached, is_redis_available


class PlanViewSet(ReadOnlyModelViewSet):
    """ViewSet для работы с тренировочными планами.

    Реализует действия:
        list: список планов текущего пользователя (PlanListSerializer).
        retrieve: подробный просмотр плана с группами и упражнениями
            (PlanDetailSerializer).
        activate: активация плана владельцем (POST).

    Permissions:
        list и activate: только авторизованные.
        retrieve: чтение всем, запись владельцу.

    Примечание:
        Чужие приватные планы возвращают 404, чтобы не раскрывать
        их существование.
    """

    # queryset нужен для генерации схемы Swagger (drf-spectacular).
    # Реальная фильтрация — в get_queryset().
    queryset = Plan.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return PlanListSerializer
        else:
            return PlanDetailSerializer

    def get_permissions(self):
        if self.action == "retrieve":
            return [IsAuthenticatedOrReadOnly()]
        return [IsAuthenticated()]

    @extend_schema(request=None, responses=PlanDetailSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def activate(self, request, pk=None):
        """Активирует план.

        Доступно только владельцу плана. Дата старта плана меняется на сегодняшнюю.

        Возвращает:
            Response: JSON подробный просмотр плана.

        Исключения:
            Http404: если план не найден или не принадлежит пользователю.
        """
        plan = self.get_object()
        plan.start_date = timezone.localdate()
        plan.save()
        return Response(PlanDetailSerializer(plan).data)

    def get_queryset(self):
        """Возвращает queryset в зависимости от действия.

        Для 'list' — список планов пользователя.
        Для 'retrieve' и 'activate' — подробный просмотр плана.
        """
        user = self.request.user
        if self.action == "list":
            return (
                Plan.objects.filter(user=user)
                .annotate(
                    amount_of_likes=Count("liked_users", distinct=True),
                    is_user_liked=Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=user.id)),
                )
                .select_related("user")
                .order_by("id")
            )
        elif self.action == "retrieve":
            if user.is_authenticated:
                visibility_filter = Q(is_public=True) | Q(user=user)
                is_user_liked = Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=user.id))
            else:
                visibility_filter = Q(is_public=True)
                is_user_liked = Value(False, output_field=BooleanField())
            return (
                Plan.objects.filter(visibility_filter)
                .annotate(
                    amount_of_likes=Count("liked_users", distinct=True),
                    is_user_liked=is_user_liked,
                )
                .prefetch_related("groups__exercises")
                .select_related("user")
                .order_by("id")
            )
        elif self.action == "activate":
            is_user_liked = Exists(Plan.liked_users.through.objects.filter(plan=OuterRef("pk"), user_id=user.id))
            return (
                Plan.objects.filter(user=user)
                .annotate(
                    amount_of_likes=Count("liked_users", distinct=True),
                    is_user_liked=is_user_liked,
                )
                .prefetch_related("groups__exercises")
                .select_related("user")
                .order_by("id")
            )


class LogCreateView(APIView):
    """Создаёт или обновляет запись о тренировке на сегодня.

    POST:
        Проверяет, что статус валидный, создаёт или обновляет о тренировке на сегодня.

    Возвращает:
        Response: JSON созданной записи (201), обновлённой записи (200) или ошибка валидации (400).

    Исключения:
        ValidationError: если указан некорректный статус.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(request=LogStatusInputSerializer, responses=LogSerializer)
    def post(self, request):
        serializer = LogStatusInputSerializer(data=request.data)
        if serializer.is_valid():
            new_status = serializer.validated_data["status"]
            log_info = Log.objects.update_or_create(
                user=request.user, date=timezone.localdate(), defaults={"status": new_status}
            )
            if log_info[1]:
                return Response(LogSerializer(log_info[0]).data, status=status.HTTP_201_CREATED)
            else:
                return Response(LogSerializer(log_info[0]).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TodayWorkoutView(APIView):
    """Показывает тренировку на сегодня.

    GET:
        Из всех активных планов выбирает упражнений которые выполняются
        сегодня и для каждого определяет количество повторений или времени.

    Возвращает:
        Response: JSON список упражнений на сегодня (200).
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(responses=TodaySerializer)
    def get(self, request):
        data = get_today_workout_cached(request.user)
        return Response(TodaySerializer(instance=data).data)


class ActivityCalendarView(APIView):
    """Показывает календарь активности.

    GET:
        Возвращает все дни заданного месяца, для каждого — статус или null.

    Возвращает:
        Response: JSON список записей о тренировках для каждого дня (200).
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter(name="year", type=int, required=False, description="Год"),
            OpenApiParameter(name="month", type=int, required=False, description="Месяц (1-12)"),
        ],
        responses=ActivityCalendarSerializer,
    )
    def get(self, request):
        serializer = ActivityQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        year = serializer.validated_data.get("year", timezone.localdate().year)
        month = serializer.validated_data.get("month", timezone.localdate().month)
        data = {"year": year, "month": month}
        logs_queryset = Log.objects.filter(user=request.user, date__year=year, date__month=month)
        logs_by_date = {log.date: log.status for log in logs_queryset}
        days_of_month = Calendar().itermonthdays(year, month)
        days = []
        for day in days_of_month:
            if day:
                if logs_by_date.get(date(year, month, day)):
                    days.append({"day": day, "status": logs_by_date.get(date(year, month, day))})
                else:
                    days.append({"day": day, "status": None})
        data["days"] = days
        return Response(ActivityCalendarSerializer(instance=data).data)


class TokenRateThrottle(AnonRateThrottle):
    scope = "token"  # будет искать ключ "token" в DEFAULT_THROTTLE_RATES


class CustomTokenObtainPairView(TokenObtainPairView):
    throttle_classes = [] if settings.LOAD_TESTING else [TokenRateThrottle]


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        health_status = {"status": "ok", "database": "ok", "cache": "ok"}
        http_status = status.HTTP_200_OK

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception as e:
            health_status["status"] = "error"
            health_status["database"] = f"error: {e}"
            http_status = status.HTTP_503_SERVICE_UNAVAILABLE

        redis_available, redis_error = is_redis_available()
        if not redis_available:
            health_status["status"] = "error"
            health_status["cache"] = f"error: {redis_error}"
            http_status = status.HTTP_503_SERVICE_UNAVAILABLE

        return Response(health_status, status=http_status)
