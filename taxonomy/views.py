from rest_framework import viewsets, permissions
from rest_framework.response import Response

from .models import Category, Sector
from .serializers import (
    CategorySerializer,
    SectorDirectorySerializer,
)


class PublicSectorsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/taxonomy/sectors/
    Public list of active sectors with their roles.
    Mirrors the shape of the frontend's `Sector` interface:
        { id, name, slug, roles: string[] }
    """
    serializer_class = SectorDirectorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        return (
            Sector.objects
            .filter(is_active=True)
            .prefetch_related("roles")
            .order_by("display_order", "name")
        )


class PublicCategoriesViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/taxonomy/categories/
    Public list of active categories with their active sectors.
    """
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        return (
            Category.objects
            .filter(is_active=True)
            .prefetch_related("sectors")
            .order_by("display_order", "name")
        )