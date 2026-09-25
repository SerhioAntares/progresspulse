from workouts.models import Exercise, Group, Plan
from rest_framework import serializers

class ExerciseSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Exercise
        fields = ['id', 'name', 'unit', 'base_value', 'progress']

class GroupSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(many=True, read_only=True)
    
    class Meta:
        model = Group
        fields = ['id', 'name', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'exercises']

class PlanListSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    plan_status = serializers.CharField(source='status', read_only=True)
    amount_of_likes = serializers.IntegerField(read_only=True)
    is_user_liked = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Plan
        fields = ['id', 'name', 'description', 'user_name', 'progress', 'is_public', 'amount_of_likes', 'plan_status', 'is_user_liked']

class PlanDetailSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    plan_status = serializers.CharField(source='status', read_only=True)
    amount_of_likes = serializers.IntegerField(read_only=True)
    is_user_liked = serializers.BooleanField(read_only=True)
    groups = GroupSerializer(many=True, read_only=True)
    
    class Meta:
        model = Plan
        fields = ['id', 'name', 'description', 'user_name', 'progress', 'is_public', 'amount_of_likes', 'plan_status', 'is_user_liked', 'groups']