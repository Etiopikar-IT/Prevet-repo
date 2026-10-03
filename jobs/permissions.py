from rest_framework.permissions import BasePermission

from accounts.models import User


class IsCompany(BasePermission):
    """
    Only authenticated company users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == User.UserType.COMPANY
        )


class IsJobSeeker(BasePermission):
    """
    Only authenticated job seekers.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == User.UserType.JOB_SEEKER
        )

