
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from unfold.admin import ModelAdmin

from .models import Job, JobApplication


def get_urls(self):
    urls = super().get_urls()

    custom_urls = [
        path(
            "<path:object_id>/extract-cv/",
            self.admin_site.admin_view(self.extract_cv_view),
            name=f"{self.opts.app_label}_{self.opts.model_name}_extract_cv",
        ),
    ]

    return custom_urls + urls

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
        "applicant_name",
        "job_seeker_link",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
    )

    search_fields = (
        "job__title",
        "first_name",
        "last_name",
        "job_seeker__user__email",
    )

    list_editable = (
        "status",
    )

    readonly_fields = (
        "applicant_email",
        "job_seeker_link",
        "first_name_display",
        "last_name_display",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Application",
            {
                "fields": (
                    "job",
                    "job_seeker_link",
                    "first_name_display",
                    "last_name_display",
                    "applicant_email",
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

    # ---------- list display ----------

    @admin.display(description="Applicant", ordering="first_name")
    def applicant_name(self, obj):
        name = f"{obj.first_name or ''} {obj.last_name or ''}".strip()
        return name or str(obj.job_seeker)

    # ---------- read-only fields in the change form ----------

    @admin.display(description="First Name")
    def first_name_display(self, obj):
        return obj.first_name or "-"

    @admin.display(description="Last Name")
    def last_name_display(self, obj):
        return obj.last_name or "-"

    @admin.display(description="Email")
    def applicant_email(self, obj):
        if not obj.job_seeker or not obj.job_seeker.user:
            return "-"
        email = obj.job_seeker.user.email
        return format_html('<a href="mailto:{}">{}</a>', email, email)

    @admin.display(description="Job Seeker")
    def job_seeker_link(self, obj):
        if not obj.job_seeker:
            return "-"

        meta = obj.job_seeker._meta
        try:
            url = reverse(
                f"admin:{meta.app_label}_{meta.model_name}_change",
                args=[obj.job_seeker.pk],
            )
        except NoReverseMatch:
            return str(obj.job_seeker)

        return format_html(
            '<a href="{}">{}</a>',
            url,
            obj.job_seeker,
        )