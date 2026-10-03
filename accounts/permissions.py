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
    
    