from rest_framework import generics
from workouts.models import Plan
from workouts.serializers import PlanDetailSerializer
from rest_framework.permissions import AllowAny
from django.db.models import Count, Exists, OuterRef

class PlanDetailView(generics.RetrieveAPIView):
    serializer_class = PlanDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Plan.objects.annotate(
            amount_of_likes=Count('liked_users', distinct=True),
            is_user_liked=Exists(
                Plan.liked_users.through.objects.filter(
                    plan=OuterRef('pk'), user_id=self.request.user.id
                )
            ),
        ).prefetch_related('groups__exercises').select_related('user')