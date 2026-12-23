from django.contrib import admin
from unfold.admin import ModelAdmin


from .models import VetHabeshaProfile, Partner



@admin.register(VetHabeshaProfile)
class VetHabeshaProfileAdmin(ModelAdmin):
    list_display = (
        "about_title",
        "is_active",
        "has_video",
        "updated_at",
    )
    list_filter = ("is_active",)
    search_fields = ("about_title", "about_text")
    readonly_fields = ("created_at", "updated_at")
    compressed_fields = True

    fieldsets = (
        (
            "About Vet-Habesha",
            {
                "fields": ("about_title", "about_text"),
                "classes": ["tab"],
            },
        ),
        (
            "Promotion video",
            {
                "fields": (
                    "promo_video",
                    "promo_video_poster",
                    "promo_video_caption",
                ),
                "classes": ["tab"],
            },
        ),
        (
            "Status",
            {
                "fields": ("is_active", "created_at", "updated_at"),
                "classes": ["tab"],
            },
        ),
    )

    @admin.display(boolean=True, description="Video uploaded")
    def has_video(self, obj):
        return bool(obj.promo_video)

    def has_add_permission(self, request):
        if VetHabeshaProfile.objects.exists():
            return False
        return super().has_add_permission(request)


@admin.register(Partner)
class PartnerAdmin(ModelAdmin):
    list_display = ("name", "tagline", "order", "is_active", "has_logo")
    list_filter = ("is_active",)
    search_fields = ("name", "tagline")
    list_editable = ("order", "is_active")
    ordering = ("order", "name")
    compressed_fields = True

    fieldsets = (
        ("Partner", {
            "fields": ("name", "tagline", "logo", "website"),
            "classes": ["tab"],
        }),
        ("Display", {
            "fields": ("order", "is_active"),
            "classes": ["tab"],
        }),
    )

    @admin.display(boolean=True, description="Logo uploaded")
    def has_logo(self, obj):
        return bool(obj.logo)