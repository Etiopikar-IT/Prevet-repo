from django.contrib.auth import get_user_model
from rest_framework import serializers
from djoser.serializers import (
    UserCreatePasswordRetypeSerializer,
    UserCreateSerializer as DjoserUserCreateSerializer,
)

from .models import CompanyProfile, JobSeekerProfile, Notification, TeamMember


User = get_user_model()


class UserCreateSerializer(DjoserUserCreateSerializer):
    user_type = serializers.ChoiceField(
        choices=User.UserType.choices,
        required=True,
    )

    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    re_password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    class Meta(DjoserUserCreateSerializer.Meta):
        model = User
        fields = (
            "id",
            "email",
            "user_type",
            "password",
            "re_password",
        )

    def validate(self, attrs):
        if attrs["password"] != attrs["re_password"]:
            raise serializers.ValidationError({
                "password": "Passwords do not match."
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop("re_password", None)

        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            user_type=validated_data["user_type"],
        )

        return user


class UserSerializer(serializers.ModelSerializer):
    has_profile = serializers.SerializerMethodField()
    company_id = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "user_type",
            "is_active",
            "has_profile",
            "company_id",
            "avatar_url",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_has_profile(self, obj) -> bool:
        if obj.user_type == User.UserType.COMPANY:
            return hasattr(obj, "company_profile")
        if obj.user_type == User.UserType.JOB_SEEKER:
            return hasattr(obj, "job_seeker_profile")
        return False

    def get_company_id(self, obj):
        if obj.user_type != User.UserType.COMPANY:
            return None
        company = getattr(obj, "company_profile", None)
        return company.id if company else None

    def get_avatar_url(self, obj):
        request = self.context.get("request")

        def absolute(url: str) -> str:
            return (
                request.build_absolute_uri(url)
                if request
                else url
            )

        if obj.user_type == User.UserType.JOB_SEEKER:
            profile = getattr(obj, "job_seeker_profile", None)
            if profile and profile.profile_photo:
                return absolute(profile.profile_photo.url)

        if obj.user_type == User.UserType.COMPANY:
            profile = getattr(obj, "company_profile", None)
            if profile and profile.logo:
                return absolute(profile.logo.url)

        return None


class CompanyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyProfile
        fields = (
            "id",
            "company_name",
            "logo",
            "banner",
            "description",
            "industry",
            "website",
            "phone",
            "address",
            "approval_status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "approval_status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )


class JobSeekerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobSeekerProfile
        fields = (
            "id",
            "first_name",
            "last_name",
            "profile_photo",
            "banner",
            "phone",
            "location",
            "professional_title",
            "about",
            "skills",
            "education",
            "experience",
            "cv",
            "approval_status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "approval_status",
            "rejection_reason",
            "created_at",
            "updated_at",
        )


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            "id",
            "notification_type",
            "title",
            "message",
            "is_read",
            "created_at",
        )
        read_only_fields = (
            "id",
            "notification_type",
            "title",
            "message",
            "created_at",
        )

class PublicTalentPoolSerializer(serializers.Serializer):
    """
    Payload sent by the public 'Join the talent pool' popup.
    No authentication required.
    """

    full_name = serializers.CharField(max_length=200)
    email = serializers.EmailField()
    sector = serializers.CharField(max_length=100)
    role = serializers.CharField(max_length=200)
    link = serializers.URLField(required=False, allow_blank=True)
    message = serializers.CharField(required=False, allow_blank=True)
    cv = serializers.FileField(required=False, allow_null=True)

    def validate_cv(self, value):
        if value is None:
            return value
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                "File is too large (max 5 MB)."
            )
        allowed = {
            "application/pdf",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }
        content_type = getattr(value, "content_type", None)
        if content_type and content_type not in allowed:
            raise serializers.ValidationError(
                "Upload a PDF, DOC, or DOCX file."
            )
        return value

class TeamMemberSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = TeamMember
        fields = (
            "id",
            "image",
            "image_url",
            "first_name",
            "last_name",
            "role",
            "description",
        )
        read_only_fields = ("id", "image_url")

    def get_image_url(self, obj):
        request = self.context.get("request")
        if not obj.image:
            return None
        url = obj.image.url
        if request is not None:
            return request.build_absolute_uri(url)
        return url