import logging
import threading

from django.db import close_old_connections
from django.shortcuts import get_object_or_404

from rest_framework import status as http_status
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from accounts.models import CompanyProfile, JobSeekerProfile

from .filters import JobFilter
from .models import Job, JobApplication
from .permissions import IsCompany, IsJobSeeker
from .serializers import JobApplicationSerializer, JobSerializer
from .services.cover_letter import extract_cv_text, generate_cover_letter

logger = logging.getLogger(__name__)


def _background_cover_letter(application_id: str) -> None:
    """
    Generate the cover letter off the request thread. Best-effort.

    If the server restarts mid-call, the thread dies and the cover
    letter stays blank — acceptable for a non-critical enhancement.
    """
    close_old_connections()
    try:
        try:
            application = JobApplication.objects.select_related(
                "job", "job__company", "job_seeker",
            ).get(pk=application_id)
        except JobApplication.DoesNotExist:
            logger.info(
                "Background cover letter: application %s gone",
                application_id,
            )
            return

        if application.cover_letter:
            return

        job_seeker = application.job_seeker
        cv = getattr(job_seeker, "cv", None)

        if not (cv and getattr(cv, "name", "")):
            logger.info(
                "Background cover letter: no CV on profile %s",
                job_seeker.pk,
            )
            return

        try:
            cv_text = extract_cv_text(cv)
            letter = generate_cover_letter(
                cv_text=cv_text,
                job_title=application.job.title,
                company_name=application.job.company.company_name,
                job_description=application.job.description or "",
            )
        except (ValueError, RuntimeError) as exc:
            logger.warning(
                "Background cover letter failed for %s: %s",
                application_id, exc,
            )
            return

        # Only write if still blank (don't clobber a manual edit).
        JobApplication.objects.filter(
            pk=application_id, cover_letter=""
        ).update(cover_letter=letter)

        logger.info(
            "Background cover letter generated for %s (%d chars)",
            application_id, len(letter),
        )
    except Exception:
        logger.exception(
            "Unexpected error in background cover letter for %s",
            application_id,
        )
    finally:
        close_old_connections()


class JobViewSet(viewsets.ModelViewSet):
    """
    API for creating and managing jobs.

    - list / retrieve: public (anonymous users see PUBLISHED only)
    - create / update / partial_update / destroy: companies only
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
        if self.action in ["list", "retrieve"]:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated or user.user_type == user.UserType.JOB_SEEKER:
            base = Job.objects.filter(status=Job.Status.PUBLISHED)
        elif user.user_type == user.UserType.COMPANY:
            base = Job.objects.filter(company__user=user)
        else:
            return Job.objects.none()

        base = base.select_related("company")
        return JobFilter(self.request.query_params, queryset=base).qs

    def perform_create(self, serializer):
        company = get_object_or_404(
            CompanyProfile, user=self.request.user,
        )

        if company.approval_status != CompanyProfile.ApprovalStatus.APPROVED:
            raise PermissionDenied(
                "Your company account has not been approved yet."
            )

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
    serializer_class = JobApplicationSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return JobApplication.objects.none()
        if user.user_type == user.UserType.COMPANY:
            return JobApplication.objects.filter(
                job__company__user=user
            ).select_related("job", "job__company", "job_seeker")
        if user.user_type == user.UserType.JOB_SEEKER:
            return JobApplication.objects.filter(
                job_seeker__user=user
            ).select_related("job", "job__company", "job_seeker")
        return JobApplication.objects.none()

    def create(self, request, *args, **kwargs):
        email = (request.data.get("email") or "").strip().lower()
        job_id = request.data.get("job")

        if not email:
            raise ValidationError({"email": "This field is required."})
        if not job_id:
            raise ValidationError({"job": "This field is required."})

        job = get_object_or_404(
            Job, id=job_id, status=Job.Status.PUBLISHED,
        )

        # Look up the profile — no auto-create.
        job_seeker = (
            JobSeekerProfile.objects
            .filter(user__email__iexact=email)
            .select_related("user")
            .first()
        )
        if job_seeker is None:
            raise ValidationError({
                "email": "Please join the talent pool first."
            })

        if JobApplication.objects.filter(
            job=job, job_seeker=job_seeker
        ).exists():
            raise ValidationError({
                "job": "You have already applied for this job."
            })

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        application = serializer.save(
            job=job,
            job_seeker=job_seeker,
            first_name=job_seeker.first_name,
            last_name=job_seeker.last_name,
            cover_letter="",                       # filled in by the thread
            status=JobApplication.Status.SUBMITTED,
        )

        # Fire-and-forget. The 201 returns immediately.
        threading.Thread(
            target=_background_cover_letter,
            args=(str(application.id),),
            daemon=True,
        ).start()

        return Response(
            serializer.data,
            status=http_status.HTTP_201_CREATED,
        )