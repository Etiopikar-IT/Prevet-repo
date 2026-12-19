# billing/serializers.py
from rest_framework import serializers

from .models import ApplicantPackage, PaymentMethod, ApplicantRequest
from accounts.models import JobSeekerProfile

from jobs.serializers import ShortlistedApplicantSerializer



class ApplicantPackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicantPackage
        fields = [
            "id", "name", "price", "currency",
            "applicant_count", "description",
        ]
        read_only_fields = fields


class PaymentMethodSerializer(serializers.ModelSerializer):
    kind_display = serializers.CharField(
        source="get_kind_display", read_only=True
    )

    class Meta:
        model = PaymentMethod
        fields = [
            "id", "kind", "kind_display", "label",
            "account_name", "account_number", "instructions",
        ]
        read_only_fields = fields


class ApplicantRequestSerializer(serializers.ModelSerializer):
    package = ApplicantPackageSerializer(read_only=True)
    payment_method = PaymentMethodSerializer(read_only=True)
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    applicants = serializers.SerializerMethodField()

    class Meta:
        model = ApplicantRequest
        fields = [
            "id", "reference", "job",
            "package", "price_paid", "currency", "applicant_count",
            "payment_method", "receipt",
            "status", "status_display", "rejection_reason",
            "requirements",
            "required_category", "required_sector", "required_role",
            "min_experience_level",
            "required_work_mode",
            "required_career_status",
            "required_location", "required_skills",
            "applicants",
            "created_at", "updated_at",
        ]
        read_only_fields = fields

    def get_applicants(self, obj):
        if obj.status != ApplicantRequest.Status.APPROVED:
            return []
        return ShortlistedApplicantSerializer(
            obj.released_applicants.all(), many=True
        ).data

class ApplicantRequestCreateSerializer(serializers.Serializer):
    """POST body for creating a request."""
    job = serializers.UUIDField()
    package = serializers.UUIDField()
    payment_method = serializers.UUIDField()


class ReceiptUploadSerializer(serializers.Serializer):
    receipt = serializers.FileField()


class ApplicantRequestCreateSerializer(serializers.Serializer):
    job = serializers.UUIDField()
    package = serializers.UUIDField()
    payment_method = serializers.UUIDField()

    # Requirement snapshot — all optional
    requirements = serializers.CharField(
        required=False, allow_blank=True, default=""
    )
    required_category = serializers.CharField(
        required=False, allow_blank=True, default=""
    )
    required_sector = serializers.CharField(
        required=False, allow_blank=True, default=""
    )
    required_role = serializers.CharField(
        required=False, allow_blank=True, default=""
    )
    min_experience_level = serializers.ChoiceField(
        choices=JobSeekerProfile.ExperienceLevel.choices,
        required=False,
        allow_blank=True,
        default="",
    )
    required_work_mode = serializers.ChoiceField(
        choices=JobSeekerProfile.WorkMode.choices,
        required=False,
        allow_blank=True,
        default="",
    )
    required_career_status = serializers.ChoiceField(
        choices=JobSeekerProfile.CareerStatus.choices,
        required=False,
        allow_blank=True,
        default="",
    )
    required_location = serializers.CharField(
        required=False, allow_blank=True, default=""
    )
    required_skills = serializers.CharField(
        required=False, allow_blank=True, default=""
    )