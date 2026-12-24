from rest_framework.permissions import BasePermission

from .models import User


class IsCompany(BasePermission):
    """
    Allows access only to company users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == User.UserType.COMPANY
        )


class IsJobSeeker(BasePermission):
    """
    Allows access only to job seeker users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == User.UserType.JOB_SEEKER
        )



def is_staff_user(user) -> bool:
    return bool(
        user
        and getattr(user, "is_authenticated", False)
        and (getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))
    )


class IsStaff(BasePermission):
    """Only staff / superuser accounts can access the view."""

    message = "Only staff can access this endpoint."

    def has_permission(self, request, view):
        return is_staff_user(request.user)