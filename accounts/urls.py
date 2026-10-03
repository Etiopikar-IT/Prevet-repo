from django.urls import path

from .views import (
    CompanyProfileView,
    JobSeekerProfileView,
)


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
]