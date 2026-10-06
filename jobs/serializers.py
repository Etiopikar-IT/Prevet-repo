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
                "salary_max": "Maximum salary cannot be less than minimum salary."
            })

        return attrs


class JobApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(
        source="job.title",
        read_only=True,
    )

    company_name = serializers.CharField(
        source="job.company.company_name",
        read_only=True,
    )

    job_seeker_name = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication

        fields = (
            "id",
            "job",
            "job_title",
            "company_name",
            "job_seeker_name",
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
            "status",
            "created_at",
            "updated_at",
        )

    def get_job_seeker_name(self, obj):
        return (
            f"{obj.job_seeker.first_name} "
            f"{obj.job_seeker.last_name}"
        ).strip()