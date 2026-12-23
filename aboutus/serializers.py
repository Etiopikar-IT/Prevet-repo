from rest_framework import serializers
from .models import VetHabeshaProfile, Partner


class VetHabeshaProfileSerializer(serializers.ModelSerializer):
    promo_video_url = serializers.SerializerMethodField()
    promo_video_poster_url = serializers.SerializerMethodField()

    class Meta:
        model = VetHabeshaProfile
        fields = [
            "id",
            "about_title",
            "about_text",
            "promo_video",
            "promo_video_url",
            "promo_video_poster",
            "promo_video_poster_url",
            "promo_video_caption",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]

    def _absolute_url(self, file_field):
        if not file_field:
            return None
        request = self.context.get("request")
        url = file_field.url
        return request.build_absolute_uri(url) if request else url

    def get_promo_video_url(self, obj):
        return self._absolute_url(obj.promo_video)

    def get_promo_video_poster_url(self, obj):
        return self._absolute_url(obj.promo_video_poster)


class PartnerSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Partner
        fields = [
            "id",
            "name",
            "tagline",
            "logo",
            "logo_url",
            "website",
            "order",
        ]

    def get_logo_url(self, obj):
        if not obj.logo:
            return None
        request = self.context.get("request")
        url = obj.logo.url
        return request.build_absolute_uri(url) if request else url