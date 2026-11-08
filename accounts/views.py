from django.contrib.auth import get_user_model
from rest_framework import generics, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
import logging


from .models import (
    CompanyProfile,
    JobSeekerProfile,
    Notification,
    TeamMember,
)
from .serializers import (
    CompanyProfileSerializer,
    JobSeekerProfileSerializer,
    NotificationSerializer,
    PublicTalentPoolSerializer,  
    TeamMemberSerializer
)

from .permissions import (
    IsCompany,
    IsJobSeeker,
)

from .utils import (                    
    generate_strong_password,
    send_talent_pool_credentials_email,
)

User = get_user_model()  

class CompanyProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = CompanyProfileSerializer
    permission_classes = [IsCompany]

    def get_object(self):
        profile, created = CompanyProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "company_name": ""
            }
        )

        return profile

    def perform_update(self, serializer):
        serializer.save(
            # approval_status=CompanyProfile.ApprovalStatus.PENDING,
            rejection_reason=""
        )


# class JobSeekerProfileView(generics.RetrieveUpdateAPIView):

#     serializer_class = JobSeekerProfileSerializer
#     permission_classes = [IsJobSeeker]

#     def get_object(self):
#         profile, created = JobSeekerProfile.objects.get_or_create(
#             user=self.request.user,
#             defaults={
#                 "first_name": "",
#                 "last_name": "",
#             }
#         )

#         return profile

#     def perform_update(self, serializer):
#         serializer.save(
#             # approval_status=JobSeekerProfile.ApprovalStatus.PENDING,
#             rejection_reason=""
#         )




class NotificationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """
    Notifications for the currently authenticated user.

    - list: GET /api/accounts/notifications/
    - retrieve: GET /api/accounts/notifications/:id/
    - partial_update: PATCH /api/accounts/notifications/:id/
    - mark_all_read: POST /api/accounts/notifications/mark_all_read/
    - unread_count: GET /api/accounts/notifications/unread_count/
    """

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(
            is_read=True
        )
        return Response({"updated": updated})

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({"count": count})


logger = logging.getLogger(__name__)   # ← moved to module level


def _split_name(full_name: str) -> tuple[str, str]:
    parts = (full_name or "").strip().split(maxsplit=1)
    return (parts[0] if parts else ""), (parts[1] if len(parts) > 1 else "")


class PublicTalentPoolView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @transaction.atomic
    def post(self, request):
        serializer = PublicTalentPoolSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        email = data["email"].lower().strip()
        full_name = data["full_name"].strip()
        first_name, last_name = _split_name(full_name)

        logger.info(
            "[talent-pool] request received email=%s name=%r sector=%r role=%r",
            email, full_name, data.get("sector"), data.get("role"),
        )

        about_lines = []
        if data.get("sector"):
            about_lines.append(f"Sector: {data['sector']}")
        if data.get("link"):
            about_lines.append(f"Link: {data['link']}")
        if data.get("message"):
            about_lines.append(data["message"])
        about = "\n".join(about_lines)

        professional_title = data.get("role", "")
        cv = data.get("cv")

        user = User.objects.filter(email__iexact=email).first()

        # ---------------- new user ----------------
        if user is None:
            plain_password = generate_strong_password(14)
            logger.info(
                "[talent-pool] creating new user email=%s", email
            )

            user = User.objects.create_user(
                email=email,
                password=plain_password,
                user_type=User.UserType.JOB_SEEKER,
            )

            profile = JobSeekerProfile.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                professional_title=professional_title,
                about=about,
                approval_status=JobSeekerProfile.ApprovalStatus.PENDING,
            )
            if cv is not None:
                profile.cv = cv
                profile.save(update_fields=["cv"])

            def _send():
                ok = send_talent_pool_credentials_email(
                    to_email=email,
                    full_name=full_name,
                    password=plain_password,
                )
                if ok:
                    logger.info(
                        "[talent-pool] credentials email DELIVERED to %s",
                        email,
                    )
                else:
                    logger.error(
                        "[talent-pool] credentials email NOT delivered to %s",
                        email,
                    )

            transaction.on_commit(_send)

            return Response(
                {
                    "detail": "Application received. We've emailed your login details.",
                    "created": True,
                },
                status=status.HTTP_201_CREATED,
            )

        # ---------------- existing user ----------------
        logger.info(
            "[talent-pool] existing user email=%s — updating profile", email
        )

        profile, created = JobSeekerProfile.objects.get_or_create(
            user=user,
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "professional_title": professional_title,
                "about": about,
                "approval_status": JobSeekerProfile.ApprovalStatus.PENDING,
            },
        )

        if not created:
            if first_name:
                profile.first_name = first_name
            if last_name:
                profile.last_name = last_name
            if professional_title:
                profile.professional_title = professional_title
            if about:
                existing = (profile.about or "").strip()
                profile.about = f"{existing}\n\n{about}" if existing else about
            if cv is not None:
                profile.cv = cv
            profile.approval_status = JobSeekerProfile.ApprovalStatus.PENDING
            profile.rejection_reason = ""
            profile.save()

        return Response(
            {
                "detail": "Application received. Your profile has been updated.",
                "created": created,
            },
            status=status.HTTP_200_OK,
        )

class TeamMemberListView(generics.ListAPIView):
    """
    Public list of active team members.
    """
    serializer_class = TeamMemberSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return (
            TeamMember.objects
            .filter(is_active=True)
            .order_by("display_order", "first_name")
        )