from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CompanyProfileView,
    JobSeekerProfileView,
    NotificationViewSet,
)

router = DefaultRouter()
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path(
        "company/",
        CompanyProfileView.as_view(),
        name="company-profile",
    ),
    path(
        "job-seeker/",
        JobSeekerProfileView.as_view(),
        name="job-seeker-profile",
    ),

    # The router already prefixes everything with "notifications/",
    # so include it at the root of this URLconf.
    path("", include(router.urls)),
]