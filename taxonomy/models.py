from django.db import models
import uuid


class Category(models.Model):
    """
    Top-level grouping, e.g. 'Technology & Product'.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=150,
        unique=True,
    )

    slug = models.SlugField(
        max_length=160,
        unique=True,
    )

    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Lower numbers appear first.",
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Sector(models.Model):
    """
    A sector inside a category, e.g. 'Technology'.
    Has many roles.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="sectors",
    )

    name = models.CharField(
        max_length=150,
        unique=True,
    )

    slug = models.SlugField(
        max_length=160,
        unique=True,
    )

    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Sector"
        verbose_name_plural = "Sectors"
        indexes = [
            models.Index(fields=["is_active", "category"]),
        ]

    def __str__(self):
        return self.name


class SectorRole(models.Model):
    """
    A role title that lives inside a sector, e.g. 'Software Engineer'.
    Roles are displayed as chips under their sector on the public site.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    sector = models.ForeignKey(
        Sector,
        on_delete=models.CASCADE,
        related_name="roles",
    )

    name = models.CharField(
        max_length=200,
    )

    display_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Sector Role"
        verbose_name_plural = "Sector Roles"
        constraints = [
            models.UniqueConstraint(
                fields=["sector", "name"],
                name="unique_role_per_sector",
            )
        ]
        indexes = [
            models.Index(fields=["is_active", "sector"]),
        ]

    def __str__(self):
        return f"{self.sector.name} → {self.name}"