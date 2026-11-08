from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CompanyProfileView,
    # JobSeekerProfileView,
    TeamMemberListView,
    NotificationViewSet,
    PublicTalentPoolView,   # ← new
)

router = DefaultRouter()
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path(
        "company/",
        CompanyProfileView.as_view(),
        name="company-profile",
    ),
    # path(
    #     "job-seeker/",
    #     JobSeekerProfileView.as_view(),
    #     name="job-seeker-profile",
    # ),

    # Public (unauthenticated) talent-pool submission
    path(
        "team/",
        TeamMemberListView.as_view(),
        name="team-list",
    ),
    path(
        "public/talent-pool/",
        PublicTalentPoolView.as_view(),
        name="public-talent-pool",
    ),

    path("", include(router.urls)),
]