from django.urls import path
from .views import VetHabeshaProfilePublicView, PartnerListView

urlpatterns = [
    path(
        "vet-habesha-profile/",
        VetHabeshaProfilePublicView.as_view(),
        name="vet-habesha-profile-public",
    ),
    path(
        "partners/",
        PartnerListView.as_view(),
        name="partner-list-public",
    ),
    
]