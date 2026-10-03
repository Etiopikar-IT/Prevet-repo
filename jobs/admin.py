from django.contrib import admin

from unfold.admin import ModelAdmin

from .models import Job, JobApplication


@admin.register(Job)
class JobAdmin(ModelAdmin):
    list_display = (
        "title",
        "company",
        "employment_type",
        "location",
        "status",
        "application_deadline",
        "created_at",
    )

    list_filter = (
        "status",
        "employment_type",
    )

    search_fields = (
        "title",
        "company__company_name",
        "location",
    )

    list_editable = (
        "status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Job Information",
            {
                "fields": (
                    "company",
                    "title",
                    "description",
                    "requirements",
                    "responsibilities",
                ),
            },
        ),
        (
            "Employment",
            {
                "fields": (
                    "employment_type",
                    "location",
                    "salary_min",
                    "salary_max",
                    "salary_currency",
                    "application_deadline",
                ),
            },
        ),
        (
            "Review",
            {
                "fields": (
                    "status",
                    "rejection_reason",
                ),
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )


@admin.register(JobApplication)
class JobApplicationAdmin(ModelAdmin):
    list_display = (
        "job",
        "job_seeker",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
    )

    search_fields = (
        "job__title",
        "job_seeker__first_name",
        "job_seeker__last_name",
        "job_seeker__user__email",
    )

    list_editable = (
        "status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Application",
            {
                "fields": (
                    "job",
                    "job_seeker",
                    "cover_letter",
                ),
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "status",
                ),
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

