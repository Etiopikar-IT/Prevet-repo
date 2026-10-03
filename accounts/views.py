from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import (
    CompanyProfile,
    JobSeekerProfile,
)

from .serializers import (
    CompanyProfileSerializer,
    JobSeekerProfileSerializer,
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
            approval_status=CompanyProfile.ApprovalStatus.PENDING,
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
            approval_status=JobSeekerProfile.ApprovalStatus.PENDING,
            rejection_reason=""
        )