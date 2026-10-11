"""Сериализаторы для API."""

from rest_framework import serializers

from workouts.models import Exercise, Group, Log, LogStatus, Plan


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ["id", "name", "unit", "base_value", "progress"]


class GroupSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = [
            "id",
            "name",
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
            "exercises",
        ]


class PlanListSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)
    plan_status = serializers.CharField(source="status", read_only=True)
    amount_of_likes = serializers.IntegerField(read_only=True)
    is_user_liked = serializers.BooleanField(read_only=True)

    class Meta:
        model = Plan
        fields = [
            "id",
            "name",
            "description",
            "user_name",
            "progress",
            "is_public",
            "amount_of_likes",
            "plan_status",
            "is_user_liked",
        ]


class PlanDetailSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)
    plan_status = serializers.CharField(source="status", read_only=True)
    amount_of_likes = serializers.IntegerField(read_only=True)
    is_user_liked = serializers.BooleanField(read_only=True)
    groups = GroupSerializer(many=True, read_only=True)

    class Meta:
        model = Plan
        fields = [
            "id",
            "name",
            "description",
            "user_name",
            "progress",
            "is_public",
            "amount_of_likes",
            "plan_status",
            "is_user_liked",
            "groups",
        ]


class LogStatusInputSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=LogStatus.choices)


class LogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Log
        fields = ["id", "date", "status"]


class ExerciseTodaySerializer(serializers.Serializer):
    name = serializers.CharField()
    value = serializers.CharField()


class TodaySerializer(serializers.Serializer):
    exercises = ExerciseTodaySerializer(many=True)
    has_log = serializers.BooleanField()


class ActivityQuerySerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=1, max_value=9999, required=False)
    month = serializers.IntegerField(min_value=1, max_value=12, required=False)


class DayLogSerializer(serializers.Serializer):
    day = serializers.IntegerField()
    status = serializers.ChoiceField(choices=LogStatus.choices, allow_null=True)


class ActivityCalendarSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    days = DayLogSerializer(many=True)
