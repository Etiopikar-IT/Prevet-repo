# billing/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import (
    ApplicantPackage,
    PaymentMethod,
    ApplicantRequest,
)
from .serializers import (
    ApplicantPackageSerializer,
    PaymentMethodSerializer,
    ApplicantRequestSerializer,
    ApplicantRequestCreateSerializer,
    ReceiptUploadSerializer,
)
from .services import available_shortlisted_count


class PublicPackagesViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ApplicantPackageSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    queryset = ApplicantPackage.objects.filter(is_active=True)


class PublicPaymentMethodsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentMethodSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
    queryset = PaymentMethod.objects.filter(is_active=True)


class CompanyApplicantRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicantRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type != "COMPANY":
            raise PermissionDenied("Only companies can access this endpoint.")
        company = getattr(user, "company_profile", None)
        if company is None:
            raise PermissionDenied("Company profile not found.")
        return (
            ApplicantRequest.objects
            .filter(company=company)
            .select_related("job", "package", "payment_method")
            .prefetch_related("released_applicants")     # ✅ new name
        )

    def create(self, request):
        s = ApplicantRequestCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        company = request.user.company_profile
        try:
            job = company.jobs.get(id=s.validated_data["job"])
        except Exception:
            raise ValidationError("Job not found for this company.")

        try:
            package = ApplicantPackage.objects.get(
                id=s.validated_data["package"], is_active=True
            )
        except ApplicantPackage.DoesNotExist:
            raise ValidationError("Package not found.")

        try:
            method = PaymentMethod.objects.get(
                id=s.validated_data["payment_method"], is_active=True
            )
        except PaymentMethod.DoesNotExist:
            raise ValidationError("Payment method not found.")

        # ---- Requirement snapshot from the incoming payload ----
        req_fields = {
            "requirements": s.validated_data.get("requirements", ""),
            "required_category": s.validated_data.get("required_category", ""),
            "required_sector": s.validated_data.get("required_sector", ""),
            "required_role": s.validated_data.get("required_role", ""),
            "min_experience_level": s.validated_data.get(
                "min_experience_level", ""
            ),
            "required_work_mode": s.validated_data.get(
                "required_work_mode", ""
            ),
            "required_career_status": s.validated_data.get(
                "required_career_status", ""
            ),
            "required_location": s.validated_data.get("required_location", ""),
            "required_skills": s.validated_data.get("required_skills", ""),
        }

        # Build a throwaway instance so `available_shortlisted_count`
        # can run the same `_matches()` filter that `release_applicants`
        # will use at approval time. This is what makes the quota
        # honest — it reflects the actual filtered pool, not the raw pool.
        draft = ApplicantRequest(job=job, **req_fields)

        available = available_shortlisted_count(job, draft)
        if available < package.applicant_count:
            raise ValidationError(
                f"Only {available} qualified applicants match your requirements. "
                f"Choose a smaller package or relax the filters."
            )

        req = ApplicantRequest.objects.create(
            company=company,
            job=job,
            package=package,
            price_paid=package.price,
            currency=package.currency,
            applicant_count=package.applicant_count,
            payment_method=method,
            status=ApplicantRequest.Status.PENDING_PAYMENT,
            **req_fields,
        )
        return Response(
            ApplicantRequestSerializer(req).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="upload-receipt")
    def upload_receipt(self, request, pk=None):
        req = self.get_object()
        if req.status != ApplicantRequest.Status.PENDING_PAYMENT:
            raise ValidationError(
                "Receipt can only be uploaded before review."
            )

        s = ReceiptUploadSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        req.receipt = s.validated_data["receipt"]
        req.status = ApplicantRequest.Status.PENDING_REVIEW
        req.save()
        return Response(ApplicantRequestSerializer(req).data)