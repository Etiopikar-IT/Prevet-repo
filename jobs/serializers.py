
from rest_framework import serializers

from .models import Job, JobApplication


class JobSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(
        source="company.company_name",
        read_only=True,
    )

    company_id = serializers.IntegerField(
        source="company.id",
        read_only=True,
    )

    class Meta:
        model = Job

        fields = (
            "id",
            "company",
            "company_id",
            "company_name",
            "title",
            "description",
            "requirements",
            "responsibilities",
            "location",
            "employment_type",
            "salary_min",
            "salary_max",
            "salary_currency",
            "application_deadline",
            "status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "company",
            "company_id",
            "company_name",
            "status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        salary_min = attrs.get(
            "salary_min",
            getattr(self.instance, "salary_min", None),
        )

        salary_max = attrs.get(
            "salary_max",
            getattr(self.instance, "salary_max", None),
        )

        if (
            salary_min is not None
            and salary_max is not None
            and salary_min > salary_max
        ):
            raise serializers.ValidationError({
                "salary_max": (
                    "Maximum salary cannot be less than minimum salary."
                )
            })

        return attrs


class JobApplicationSerializer(serializers.ModelSerializer):

    # Write-only input
    email = serializers.EmailField(write_only=True)

    # Read-only output
    job_title = serializers.CharField(
        source="job.title",
        read_only=True,
    )

    company_name = serializers.CharField(
        source="job.company.company_name",
        read_only=True,
    )

    job_seeker_name = serializers.SerializerMethodField()

    applicant_name = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication

        fields = (
            "id",
            "email",
            "job",
            "job_title",
            "company_name",
            "job_seeker_name",
            "applicant_name",
            "cover_letter",
            "status",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "job_title",
            "company_name",
            "job_seeker_name",
            "applicant_name",
            "cover_letter",
            "status",
            "created_at",
            "updated_at",
        )

    def validate_email(self, value):
        return value.strip().lower()

    def create(self, validated_data):
        validated_data.pop("email", None)
        return super().create(validated_data)

    def get_job_seeker_name(self, obj):
        return (
            f"{obj.job_seeker.first_name} "
            f"{obj.job_seeker.last_name}"
        ).strip()

    def get_applicant_name(self, obj):
        name = (
            f"{obj.first_name or ''} "
            f"{obj.last_name or ''}"
        ).strip()

        return name or self.get_job_seeker_name(obj)


class ShortlistedApplicantSerializer(serializers.ModelSerializer):
    """
    Anonymized serializer for companies to review shortlisted applicants.

    Only exposes professional qualifications. No PII (name, photo,
    email, phone, location) is included — the company must go through
    the platform to contact the candidate.
    """

    # Pull qualification fields from the related JobSeekerProfile
    professional_title = serializers.CharField(
        source="job_seeker.professional_title",
        read_only=True,
    )
    category = serializers.CharField(
        source="job_seeker.category",
        read_only=True,
    )
    sector = serializers.CharField(
        source="job_seeker.sector",
        read_only=True,
    )
    role = serializers.CharField(
        source="job_seeker.role",
        read_only=True,
    )
    career_status = serializers.CharField(
        source="job_seeker.get_career_status_display",
        read_only=True,
    )
    experience_level = serializers.CharField(
        source="job_seeker.get_experience_level_display",
        read_only=True,
    )
    work_mode = serializers.CharField(
        source="job_seeker.get_work_mode_display",
        read_only=True,
    )
    skills = serializers.CharField(
        source="job_seeker.skills",
        read_only=True,
    )
    about = serializers.CharField(
        source="job_seeker.about",
        read_only=True,
    )
    education = serializers.CharField(
        source="job_seeker.education",
        read_only=True,
    )
    experience = serializers.CharField(
        source="job_seeker.experience",
        read_only=True,
    )

    # Application-level info that is safe to expose
    cover_letter = serializers.CharField(read_only=True)
    status = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )
    applied_at = serializers.DateTimeField(
        source="created_at",
        read_only=True,
    )

    # Stable anonymous handle so the company can refer to a candidate
    # without knowing who they are. (Not the user UUID.)
    candidate_ref = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication
        fields = [
            "id",
            "candidate_ref",
            "professional_title",
            "category",
            "sector",
            "role",
            "career_status",
            "experience_level",
            "work_mode",
            "skills",
            "about",
            "education",
            "experience",
            "cover_letter",
            "status",
            "applied_at",
        ]
        read_only_fields = fields

    def get_candidate_ref(self, obj):
        """
        Short, non-reversible reference the company can quote when
        asking the platform to contact a candidate.
        """
        return f"CAND-{str(obj.id).split('-')[0].upper()}"