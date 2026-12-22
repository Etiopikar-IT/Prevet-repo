import logging

from django.shortcuts import get_object_or_404

from rest_framework import status as http_status
from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from accounts.models import CompanyProfile, JobSeekerProfile

from .filters import JobFilter
from .models import Job, JobApplication
from .permissions import IsCompany
from .serializers import (
    JobApplicationSerializer,
    JobSerializer,
    ShortlistedJobApplicationSerializer,
)
from .services.cover_letter import extract_cv_text

from rest_framework.exceptions import PermissionDenied




logger = logging.getLogger(__name__)

def _generate_cover_letter_for(application_id: str) -> None:
    """
    Generate and persist the cover letter for a single application.

    Runs synchronously inside the request now. Failures are logged and
    swallowed so a Gemini hiccup never turns a successful application
    into a 500.
    """
    close_old_connections()
    logger.info("[cover-letter] start application=%s", application_id)

    try:
        try:
            application = JobApplication.objects.select_related(
                "job", "job__company", "job_seeker",
            ).get(pk=application_id)
        except JobApplication.DoesNotExist:
            logger.info(
                "[cover-letter] application %s gone, aborting", application_id,
            )
            return

        if application.cover_letter:
            logger.info(
                "[cover-letter] application %s already has a cover letter, skipping",
                application_id,
            )
            return

        job_seeker = application.job_seeker
        cv = getattr(job_seeker, "cv", None)
        cv_name = getattr(cv, "name", "") if cv else ""
        logger.info(
            "[cover-letter] job_seeker=%s cv_name=%r",
            job_seeker.pk, cv_name,
        )

        if not cv_name:
            logger.warning(
                "[cover-letter] no CV on profile %s, aborting", job_seeker.pk,
            )
            return

        # 1) Extract text from CV
        try:
            cv_text = extract_cv_text(cv)
        except Exception as exc:
            logger.exception(
                "[cover-letter] CV extraction failed for %s: %s",
                application_id, exc,
            )
            return

        # 2) Generate via Gemini
        try:
            letter = generate_cover_letter(
                cv_text=cv_text,
                job_title=application.job.title,
                company_name=application.job.company.company_name,
                job_description=application.job.description or "",
            )
        except Exception as exc:
            logger.exception(
                "[cover-letter] Gemini generation failed for %s: %s",
                application_id, exc,
            )
            return

        # 3) Save only if still blank (don't clobber manual edits)
        updated = JobApplication.objects.filter(
            pk=application_id, cover_letter=""
        ).update(cover_letter=letter)
        logger.info(
            "[cover-letter] saved cover letter for %s (%d chars, updated=%d row)",
            application_id, len(letter), updated,
        )
    except Exception:
        logger.exception(
            "[cover-letter] unexpected error for %s", application_id,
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

    def create(self, request, *args, **kwargs):

        email = (
            request.data.get("email") or ""
        ).strip().lower()

        job_id = request.data.get("job")

        if not email:
            raise ValidationError({
                "email": "This field is required."
            })

        if not job_id:
            raise ValidationError({
                "job": "This field is required."
            })

        job = get_object_or_404(
            Job,
            id=job_id,
            status=Job.Status.PUBLISHED,
        )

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
            job=job,
            job_seeker=job_seeker,
        ).exists():
            raise ValidationError({
                "job": "You have already applied for this job."
            })

        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        # ----------------------------------
        # Extract CV text
        # ----------------------------------

        cover_letter = ""

        try:
            cv_file = job_seeker.cv

            if cv_file:
                cover_letter = extract_cv_text(cv_file)

                logger.info(
                    "CV successfully extracted for job seeker %s",
                    job_seeker.pk,
                )

            else:
                logger.warning(
                    "No CV uploaded for job seeker %s",
                    job_seeker.pk,
                )

        except Exception:
            logger.exception(
                "CV extraction failed for job seeker %s",
                job_seeker.pk,
            )

            # Application can still be submitted.
            cover_letter = ""

        # ----------------------------------
        # Create job application
        # ----------------------------------

        application = serializer.save(
            job=job,
            job_seeker=job_seeker,
            first_name=job_seeker.first_name,
            last_name=job_seeker.last_name,
            cover_letter=cover_letter,
            status=JobApplication.Status.SUBMITTED,
        )

        return Response(
            self.get_serializer(application).data,
            status=http_status.HTTP_201_CREATED,
        )



class ShortlistedApplicantsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/shortlisted-applicants/
    Returns anonymized shortlisted JobApplications scoped to the
    requesting company. One entry per application.
    """
    serializer_class = ShortlistedJobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.user_type != "COMPANY":
            raise PermissionDenied("Only companies can access this endpoint.")

        company = getattr(user, "company_profile", None)
        if company is None:
            raise PermissionDenied("Company profile not found.")

        return (
            JobApplication.objects
            .filter(
                job__company=company,
                status=JobApplication.Status.SHORTLISTED,
            )
            .select_related("job", "job_seeker", "job__company")
            .order_by("-created_at")
        )