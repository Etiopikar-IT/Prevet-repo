from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from .models import News


@admin.register(News)
class NewsAdmin(ModelAdmin):
    list_display = (
        "title",
        "category",
        "is_published",
        "created_at",
    )
    list_filter = ("category", "is_published")
    search_fields = ("title", "excerpt", "body")
    list_editable = ("is_published",)
    ordering = ("-created_at",)
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            "Content",
            {
                "fields": (
                    "title",
                    "slug",
                    "category",
                    "excerpt",
                    "body",
                ),
            },
        ),
        (
            "Media & links",
            {
                "fields": (
                    "cover_image",
                    "external_url",
                ),
            },
        ),
        (
            "Publishing",
            {
                "fields": (
                    "is_published",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )