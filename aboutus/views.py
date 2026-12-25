from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import VetHabeshaProfile, Partner
from .serializers import VetHabeshaProfileSerializer, PartnerSerializer


class VetHabeshaProfilePublicView(generics.RetrieveAPIView):
    """
    GET /api/aboutus/vet-habesha-profile/
    Returns the active Vet-Habesha profile (about text + promo video URLs).
    Public — no authentication required.
    """
    permission_classes = [AllowAny]
    serializer_class = VetHabeshaProfileSerializer

    def get_object(self):
        return VetHabeshaProfile.objects.filter(is_active=True).first()

    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        if not obj:
            return Response(
                {"detail": "No Vet-Habesha profile configured yet."},
                status=404,
            )
        serializer = self.get_serializer(obj)
        return Response(serializer.data)


class PartnerListView(generics.ListAPIView):
    """
    GET /api/aboutus/partners/
    Public list of active partners, ordered.
    """
    permission_classes = [AllowAny]
    serializer_class = PartnerSerializer

    def get_queryset(self):
        return Partner.objects.filter(is_active=True).order_by("order", "name")

