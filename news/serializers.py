from rest_framework import serializers

from .models import News


class NewsSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(
        source="get_category_display",
        read_only=True,
    )

    class Meta:
        model = News
        fields = (
            "id",
            "title",
            "slug",
            "category",
            "category_display",
            "excerpt",
            "body",
            "cover_image",
            "external_url",
            "is_published",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "slug",
            "created_at",
            "updated_at",
        )