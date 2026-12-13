from rest_framework import serializers

from .models import Category, Sector, SectorRole


class SectorRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SectorRole
        fields = ["id", "name"]
        read_only_fields = fields


class SectorSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = Sector
        fields = ["id", "name", "slug", "roles"]
        read_only_fields = fields

    def get_roles(self, obj):
        # Uses the prefetched active roles attached in the viewset
        return [role.name for role in obj.roles.all()]


class CategorySerializer(serializers.ModelSerializer):
    sectors = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "sectors"]
        read_only_fields = fields

    def get_sectors(self, obj):
        return [
            {"id": s.id, "name": s.name, "slug": s.slug}
            for s in obj.sectors.all()
        ]


class SectorDirectorySerializer(serializers.ModelSerializer):
    """
    Full public payload — mirrors the shape of CONFIG.sectors
    but with extra metadata (id, slug).
    """
    roles = serializers.SerializerMethodField()

    class Meta:
        model = Sector
        fields = ["id", "name", "slug", "roles"]
        read_only_fields = fields

    def get_roles(self, obj):
        return [role.name for role in obj.roles.all()]