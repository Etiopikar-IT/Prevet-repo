from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

from djoser.serializers import UserCreateSerializer as DjoserUserCreateSerializer

from .models import (
    CompanyProfile,
    JobSeekerProfile,
)


User = get_user_model()


class UserCreateSerializer(DjoserUserCreateSerializer):
    """
    Registration serializer.

    Creates only the User account.
    The company/job seeker profile is created separately.
    """

    class Meta(DjoserUserCreateSerializer.Meta):
        model = User
        fields = (
            "id",
            "email",
            "user_type",
            "password",
            "re_password",
        )
        extra_kwargs = {
            "password": {
                "write_only": True,
            },
            "re_password": {
                "write_only": True,
            },
        }

    def validate_user_type(self, value):
        valid_types = {
            User.UserType.COMPANY,
            User.UserType.JOB_SEEKER,
        }

        if value not in valid_types:
            raise serializers.ValidationError(
                "Invalid user type."
            )

        return value

    def validate(self, attrs):
        password = attrs.get("password")
        re_password = attrs.get("re_password")

        if password != re_password:
            raise serializers.ValidationError({
                "password": "Passwords do not match."
            })

        validate_password(password)

        return attrs


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "user_type",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "email",
            "user_type",
            "is_active",
            "created_at",
            "updated_at",
        )

class CompanyProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = CompanyProfile

        fields = (
            "id",
            "company_name",
            "logo",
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

