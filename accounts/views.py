from rest_framework import generics, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    CompanyProfile,
    JobSeekerProfile,
    Notification,
)
from .serializers import (
    CompanyProfileSerializer,
    JobSeekerProfileSerializer,
    NotificationSerializer,
)

from .permissions import (
    IsCompany,
    IsJobSeeker,
)

class CompanyProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = CompanyProfileSerializer
    permission_classes = [IsCompany]

    def get_object(self):
        profile, created = CompanyProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "company_name": ""
            }
        )

        return profile

    def perform_update(self, serializer):
        serializer.save(
            # approval_status=CompanyProfile.ApprovalStatus.PENDING,
            rejection_reason=""
        )


class JobSeekerProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = JobSeekerProfileSerializer
    permission_classes = [IsJobSeeker]

    def get_object(self):
        profile, created = JobSeekerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "first_name": "",
                "last_name": "",
            }
        )

        return profile

    def perform_update(self, serializer):
        serializer.save(
            # approval_status=JobSeekerProfile.ApprovalStatus.PENDING,
            rejection_reason=""
        )




class NotificationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """
    Notifications for the currently authenticated user.

    - list: GET /api/accounts/notifications/
    - retrieve: GET /api/accounts/notifications/:id/
    - partial_update: PATCH /api/accounts/notifications/:id/
    - mark_all_read: POST /api/accounts/notifications/mark_all_read/
    - unread_count: GET /api/accounts/notifications/unread_count/
    """

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(
            is_read=True
        )
        return Response({"updated": updated})

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({"count": count})