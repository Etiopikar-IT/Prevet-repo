from rest_framework.routers import DefaultRouter

from .views import (
    JobApplicationViewSet,
    JobViewSet,
    ShortlistedApplicantsViewSet,
)


router = DefaultRouter()

router.register(
    "jobs",
    JobViewSet,
    basename="job",
)

router.register(
    "applications",
    JobApplicationViewSet,
    basename="application",
)

# Anonymized shortlisted applicants for the requesting company
# GET /api/shortlisted-applicants/
router.register(
    "shortlisted-applicants",
    ShortlistedApplicantsViewSet,
    basename="shortlisted-applicant",
)


urlpatterns = router.urls