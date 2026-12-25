from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CompanyProfileView,
    # JobSeekerProfileView,
    TeamMemberListView,
    NotificationViewSet,
    PublicTalentPoolView,   # ← new
    FAQViewSet,             # ← new
    PublicStatsView,
    TalentPoolCheckView,    # ← new

)

router = DefaultRouter()
router.register("notifications", NotificationViewSet, basename="notification")
router.register(r"faqs", FAQViewSet, basename="faq")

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
        path("", include(router.urls)
    ),
    path("public/stats/", PublicStatsView.as_view(), name="public-stats"),
    path(
        "public/talent-pool/",
        PublicTalentPoolView.as_view(),
        name="public-talent-pool",
    ),
    path(
        "public/talent-pool/check/",
        TalentPoolCheckView.as_view(),
        name="talent-pool-check",
    ),

    path("", include(router.urls)),

]