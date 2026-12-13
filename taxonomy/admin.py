from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import Category, Sector, SectorRole


class SectorRoleInline(TabularInline):
    model = SectorRole
    extra = 1
    fields = ("name", "display_order", "is_active")
    tab = True  # Unfold renders inline as its own tab when in a TabularInline group


class SectorInline(TabularInline):
    model = Sector
    extra = 1
    fields = ("name", "slug", "display_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = (
        "name",
        "slug",
        "display_order",
        "is_active",
        "sector_count",
        "created_at",
    )
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    list_editable = ("display_order", "is_active")
    ordering = ("display_order", "name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    inlines = [SectorInline]

    fieldsets = (
        (
            "Category",
            {
                "fields": (
                    "name",
                    "slug",
                    "display_order",
                    "is_active",
                ),
            },
        ),
        (
            "Metadata",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(description="Sectors")
    def sector_count(self, obj):
        return obj.sectors.count()


@admin.register(Sector)
class SectorAdmin(ModelAdmin):
    list_display = (
        "name",
        "category",
        "slug",
        "display_order",
        "is_active",
        "role_count",
        "created_at",
    )
    list_filter = ("is_active", "category")
    search_fields = ("name", "slug", "category__name")
    list_editable = ("display_order", "is_active")
    list_select_related = ("category",)
    ordering = ("category__display_order", "display_order", "name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("category",)
    inlines = [SectorRoleInline]

    fieldsets = (
        (
            "Sector",
            {
                "fields": (
                    "category",
                    "name",
                    "slug",
                    "display_order",
                    "is_active",
                ),
            },
        ),
        (
            "Metadata",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(description="Roles")
    def role_count(self, obj):
        return obj.roles.count()


@admin.register(SectorRole)
class SectorRoleAdmin(ModelAdmin):
    list_display = (
        "name",
        "sector",
        "display_order",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "sector__category", "sector")
    search_fields = ("name", "sector__name")
    list_editable = ("display_order", "is_active")
    list_select_related = ("sector", "sector__category")
    ordering = ("sector__name", "display_order", "name")
    readonly_fields = ("created_at",)

    fieldsets = (
        (
            "Role",
            {
                "fields": (
                    "sector",
                    "name",
                    "display_order",
                    "is_active",
                ),
            },
        ),
        (
            "Metadata",
            {
                "fields": ("created_at",),
                "classes": ("collapse",),
            },
        ),
    )