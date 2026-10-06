from django.contrib import admin

from unfold.admin import ModelAdmin

from .models import User, CompanyProfile, JobSeekerProfile, Notification


@admin.register(User)
class UserAdmin(ModelAdmin):
    list_display = (
        "email",
        "user_type",
        "is_active",
        "is_staff",
        "created_at",
    )

    list_filter = (
        "user_type",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "email",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "last_login",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Account",
            {
                "fields": (
                    "email",
                    "password",
                    "user_type",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Dates",
            {
                "fields": (
                    "last_login",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            "Account",
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "user_type",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )

@admin.register(CompanyProfile)
class CompanyProfileAdmin(ModelAdmin):
    list_display = (
        "company_name",
        "user",
        "industry",
        "approval_status",
        "created_at",
    )

    list_filter = (
        "approval_status",
        "industry",
    )

    search_fields = (
        "company_name",
        "user__email",
        "industry",
    )

    list_editable = (
        "approval_status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Company Information",
            {
                "fields": (
                    "user",
                    "company_name",
                    "logo",
                    "description",
                    "industry",
                    "website",
                    "phone",
                    "address",
                ),
            },
        ),
        (
            "Review",
            {
                "fields": (
                    "approval_status",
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

@admin.register(JobSeekerProfile)
class JobSeekerProfileAdmin(ModelAdmin):
    list_display = (
        "first_name",
        "last_name",
        "user",
        "professional_title",
        "approval_status",
        "created_at",
    )

    list_filter = (
        "approval_status",
    )

    search_fields = (
        "first_name",
        "last_name",
        "user__email",
        "professional_title",
        "location",
    )

    list_editable = (
        "approval_status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Personal Information",
            {
                "fields": (
                    "user",
                    "first_name",
                    "last_name",
                    "profile_photo",
                    "phone",
                    "location",
                ),
            },
        ),
        (
            "Professional Information",
            {
                "fields": (
                    "professional_title",
                    "about",
                    "skills",
                    "education",
                    "experience",
                    "cv",
                ),
            },
        ),
        (
            "Review",
            {
                "fields": (
                    "approval_status",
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

@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = (
        "title",
        "user",
        "notification_type",
        "is_read",
        "created_at",
    )

    list_filter = (
        "notification_type",
        "is_read",
    )

    search_fields = (
        "title",
        "message",
        "user__email",
    )

    list_editable = (
        "is_read",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "created_at",
    )

    fieldsets = (
        (
            "Recipient",
            {
                "fields": (
                    "user",
                    "is_read",
                )
            },
        ),
        (
            "Notification",
            {
                "fields": (
                    "notification_type",
                    "title",
                    "message",
                )
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                ),
            },
        ),
    )