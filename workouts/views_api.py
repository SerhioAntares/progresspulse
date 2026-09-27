from rest_framework import generics
from workouts.models import Plan
from workouts.serializers import PlanDetailSerializer
from django.db.models import Count, Exists, OuterRef, Q, Value, BooleanField

class PlanDetailView(generics.RetrieveAPIView):
    serializer_class = PlanDetailSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated:
            visibility_filter = Q(is_public=True) | Q(user=user)
            is_user_liked = Exists(Plan.liked_users.through.objects.filter(plan=OuterRef('pk'), user_id=user.id))
        else:
            visibility_filter = Q(is_public=True)
            is_user_liked = Value(False, output_field=BooleanField())
        return Plan.objects.filter(visibility_filter).annotate(
            amount_of_likes = Count('liked_users', distinct=True), 
            is_user_liked = is_user_liked
        ).prefetch_related('groups__exercises').select_related('user')