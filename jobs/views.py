from django.shortcuts import get_object_or_404

from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated

from accounts.models import (
    CompanyProfile,
    JobSeekerProfile,
)

from .filters import JobFilter
from .models import Job, JobApplication
from .permissions import IsCompany, IsJobSeeker
from .serializers import (
    JobApplicationSerializer,
    JobSerializer,
)


class JobViewSet(viewsets.ModelViewSet):
    """
    API for creating and managing jobs.
    """

    serializer_class = JobSerializer
    filterset_class = JobFilter
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "description", "company__company_name"]
    ordering_fields = [
        "created_at",
        "salary_min",
        "salary_max",
        "application_deadline",
    ]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsCompany()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Job.objects.none()

        if user.user_type == user.UserType.COMPANY:
            queryset = Job.objects.filter(company__user=user)
        elif user.user_type == user.UserType.JOB_SEEKER:
            queryset = Job.objects.filter(status=Job.Status.PUBLISHED)
        else:
            return Job.objects.none()

        queryset = queryset.select_related("company")

        # Apply filters on top of the role-scoped queryset so a
        # job seeker can't widen their view via query params.
        return JobFilter(self.request.query_params, queryset=queryset).qs

    def perform_create(self, serializer):
        company = get_object_or_404(
            CompanyProfile,
            user=self.request.user,
        )

        if company.approval_status != CompanyProfile.ApprovalStatus.APPROVED:
            raise PermissionDenied(
                "Your company account has not been approved yet."
            )

        # Require a minimally complete profile before allowing job posts.
        missing = self._missing_profile_fields(company)
        if missing:
            raise PermissionDenied(
                "Please complete your company profile before posting a job. "
                f"Missing: {', '.join(missing)}."
            )

        serializer.save(
            company=company,
            status=Job.Status.PENDING,
        )

    def perform_update(self, serializer):
        serializer.save(
            status=Job.Status.PENDING,
            rejection_reason="",
        )

    @staticmethod
    def _missing_profile_fields(company) -> list[str]:
        """Return a list of human-readable names of missing required fields."""
        required = [
            ("company_name", "company name"),
            ("industry", "industry"),
            ("description", "description"),
            ("address", "address"),
            ("phone", "phone"),
        ]

        missing = []
        for field, label in required:
            value = getattr(company, field, "") or ""
            if not str(value).strip():
                missing.append(label)

        return missing
        
class JobApplicationViewSet(
    viewsets.GenericViewSet,
    viewsets.mixins.CreateModelMixin,
    viewsets.mixins.ListModelMixin,
    viewsets.mixins.RetrieveModelMixin,
):
    """
    Create and view job applications.

    Applications cannot be edited by companies or job seekers.
    """

    serializer_class = JobApplicationSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsJobSeeker()]

        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return JobApplication.objects.none()

        if user.user_type == user.UserType.COMPANY:
            return JobApplication.objects.filter(
                job__company__user=user
            ).select_related(
                "job",
                "job__company",
                "job_seeker",
            )

        if user.user_type == user.UserType.JOB_SEEKER:
            return JobApplication.objects.filter(
                job_seeker__user=user
            ).select_related(
                "job",
                "job__company",
                "job_seeker",
            )

        return JobApplication.objects.none()

    def perform_create(self, serializer):
        job_seeker = get_object_or_404(
            JobSeekerProfile,
            user=self.request.user,
        )

        if (
            job_seeker.approval_status
            != JobSeekerProfile.ApprovalStatus.APPROVED
        ):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied(
                "Your job seeker profile has not been approved yet."
            )

        job_id = self.request.data.get("job")

        job = get_object_or_404(
            Job,
            id=job_id,
            status=Job.Status.PUBLISHED,
        )

        if JobApplication.objects.filter(
            job=job,
            job_seeker=job_seeker,
        ).exists():
            from rest_framework.exceptions import ValidationError

            raise ValidationError({
                "job": "You have already applied for this job."
            })

        serializer.save(
            job=job,
            job_seeker=job_seeker,
            status=JobApplication.Status.SUBMITTED,
        )