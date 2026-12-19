# billing/admin.py
from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from .models import ApplicantPackage, PaymentMethod, ApplicantRequest
from .services import release_applicants, available_shortlisted_count
from accounts.models import Notification


@admin.register(ApplicantPackage)
class ApplicantPackageAdmin(ModelAdmin):
    list_display = ("name", "price", "currency", "applicant_count", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    ordering = ("display_order", "price")


@admin.register(PaymentMethod)
class PaymentMethodAdmin(ModelAdmin):
    list_display = ("label", "kind", "account_name", "account_number", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    ordering = ("display_order", "label")


@admin.register(ApplicantRequest)
class ApplicantRequestAdmin(ModelAdmin):
    list_display = (
        "reference", "company", "job", "applicant_count",
        "price_paid", "currency", "status", "receipt_link", "created_at",
    )
    list_filter = ("status", "payment_method")
    search_fields = ("reference", "company__company_name", "job__title")
    readonly_fields = (
        "reference", "company", "job", "package",
        "price_paid", "currency", "applicant_count",
        "receipt_preview",
        "reviewed_by", "reviewed_at",
        "released_applicants",    
        "created_at", "updated_at",
    )
    fieldsets = (
        ("Request", {
            "fields": ("reference", "company", "job", "package",
                       "price_paid", "currency", "applicant_count"),
        }),
        ("Payment", {
            "fields": ("payment_method", "receipt", "receipt_preview"),
        }),
        ("Review", {
            "fields": ("status", "rejection_reason", "reviewed_by", "reviewed_at"),
        }),
        ("Meta", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
    actions = ["approve_and_release", "reject_request"]

    @admin.display(description="Receipt")
    def receipt_link(self, obj):
        if not obj.receipt:
            return "—"
        return format_html('<a href="{}" target="_blank">View</a>', obj.receipt.url)

    @admin.display(description="Receipt preview")
    def receipt_preview(self, obj):
        if not obj.receipt:
            return "—"
        return format_html(
            '<img src="{}" style="max-height:320px;border-radius:8px;" />',
            obj.receipt.url,
        )

    @admin.action(description="Approve and release applicants")
    def approve_and_release(self, request, queryset):
        for req in queryset:
            if req.status != ApplicantRequest.Status.PENDING_REVIEW:
                continue
            released = release_applicants(req)
            req.status = ApplicantRequest.Status.APPROVED
            req.reviewed_by = request.user
            req.reviewed_at = timezone.now()
            req.save()

            Notification.objects.create(
                user=req.company.user,
                notification_type=Notification.NotificationType.GENERAL,
                title="Applicants released",
                message=(
                    f'Your request {req.reference} for "{req.job.title}" '
                    f'was approved. {len(released)} qualified applicants '
                    f'are now available.'
                ),
            )
        self.message_user(request, "Approved and released.")

    @admin.action(description="Reject request")
    def reject_request(self, request, queryset):
        # you can wire a form for the reason — for now reject silently
        for req in queryset:
            req.status = ApplicantRequest.Status.REJECTED
            req.reviewed_by = request.user
            req.reviewed_at = timezone.now()
            req.save()
        self.message_user(request, "Rejected.")