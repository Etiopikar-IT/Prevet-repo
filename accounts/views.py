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
from rest_framework.filters import OrderingFilter
from .models import CompanyProfile, JobSeekerProfile



from .models import (
    CompanyProfile,
    JobSeekerProfile,
    Notification,
    TeamMember,
    FAQ,
)
from .serializers import (
    CompanyProfileSerializer,
    JobSeekerProfileSerializer,
    NotificationSerializer,
    PublicTalentPoolSerializer,  
    TeamMemberSerializer,
    FAQSerializer,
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
            "[talent-pool] request received email=%s name=%r",
            email, full_name,
        )

        # ---------- NEW: exists check ----------
        existing_user = (
            User.objects
            .filter(email__iexact=email, user_type=User.UserType.JOB_SEEKER)
            .first()
        )
        existing_profile = (
            JobSeekerProfile.objects.filter(user=existing_user).first()
            if existing_user
            else None
        )

        if existing_profile and not data.get("update"):
            return Response(
                {
                    "detail": (
                        "A profile already exists for this email. "
                        "Send again with update=true to overwrite it."
                    ),
                    "exists": True,
                },
                status=status.HTTP_409_CONFLICT,
            )
        # ---------- END NEW ----------

        category = data.get("category", "").strip()
        sector = data.get("sector", "").strip()
        role = data.get("role", "").strip()
        career_status = data.get("career_status", "").strip()
        experience_level = data.get("experience_level", "").strip()
        work_mode = data.get("work_mode", "").strip()
        location = data.get("location", "").strip()
        telegram = data.get("telegram", "").strip()


        about_lines = []

        if data.get("link"):
            about_lines.append(f"Link: {data['link']}")

        if data.get("message"):
            about_lines.append(data["message"])

        about = "\n".join(about_lines)

        professional_title = role
        cv = data.get("cv")

        structured = {
            "category": category,
            "sector": sector,
            "role": role,
            "career_status": career_status,
            "experience_level": experience_level,
            "work_mode": work_mode,
            "location": location,
            "telegram": telegram,
        }

        structured = {
            key: value
            for key, value in structured.items()
            if value
        }

        user = User.objects.filter(email__iexact=email).first()
        is_new_user = user is None

        # ---------------------------------
        # Create user if it doesn't exist
        # ---------------------------------
        if is_new_user:
            plain_password = generate_strong_password(14)

            logger.info(
                "[talent-pool] creating new user email=%s",
                email,
            )

            user = User.objects.create_user(
                email=email,
                password=plain_password,
                user_type=User.UserType.JOB_SEEKER,
            )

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

        # ---------------------------------
        # Validate existing account
        # ---------------------------------
        elif user.user_type != User.UserType.JOB_SEEKER:
            return Response(
                {
                    "detail": (
                        "This email belongs to a company account. "
                        "Please use a different email address."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ---------------------------------
        # Create or retrieve job seeker profile
        # ---------------------------------
        profile, created = JobSeekerProfile.objects.get_or_create(
            user=user,
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "professional_title": professional_title,
                "about": about,
                "approval_status": (
                    JobSeekerProfile.ApprovalStatus.PENDING
                ),
                **structured,
            },
        )

        # ---------------------------------
        # Update existing profile
        # ---------------------------------
        if not created:
            if first_name:
                profile.first_name = first_name

            if last_name:
                profile.last_name = last_name

            if professional_title:
                profile.professional_title = professional_title

            for field, value in structured.items():
                setattr(profile, field, value)

            if about:
                existing = (profile.about or "").strip()
                profile.about = (
                    f"{existing}\n\n{about}"
                    if existing else about
                )

            if cv is not None:
                profile.cv = cv

            # Preserve the existing approval status.
            # Do not automatically approve a rejected or pending profile.

            profile.save()

        # ---------------------------------
        # Upload CV for newly created profile
        # ---------------------------------
        elif cv is not None:
            profile.cv = cv
            profile.save(update_fields=["cv", "updated_at"])

        logger.info(
            "[talent-pool] profile %s user=%s",
            "created" if created else "updated",
            email,
        )

        if is_new_user:
            return Response(
                {
                    "detail": (
                        "Application received. "
                        "We've emailed your login details."
                    ),
                    "created": True,
                    "profile_id": str(profile.id),
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            {
                "detail": (
                    "Application received. "
                    "Your profile has been updated."
                ),
                "created": created,
                "profile_id": str(profile.id),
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


class FAQViewSet(
    viewsets.GenericViewSet,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
):
    """
    Public, read-only FAQ endpoint. No authentication required.
    Only returns active FAQs.
    """
    serializer_class = FAQSerializer
    permission_classes = [AllowAny]
    filter_backends = [OrderingFilter]
    ordering_fields = ["display_order", "created_at", "category"]
    ordering = ["display_order", "-created_at"]

    def get_queryset(self):
        queryset = FAQ.objects.filter(is_active=True)

        # Optional: ?category=job_seekers
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category=category)

        return queryset


class PublicStatsView(APIView):
    """
    Public, unauthenticated stats for the landing page.

    GET /api/accounts/public/stats/

    Returns:
        {
            "companies": <int>,      # approved companies
            "candidates": <int>,     # approved job seekers
            "sectors": <int>,        # distinct industries among approved companies
        }
    """

    permission_classes = [AllowAny]
    authentication_classes = []  # no auth header required or expected

    def get(self, request):
        approved_company = CompanyProfile.ApprovalStatus.APPROVED
        approved_seeker = JobSeekerProfile.ApprovalStatus.APPROVED

        companies = CompanyProfile.objects.filter(
            approval_status=approved_company
        ).count()

        candidates = JobSeekerProfile.objects.filter(
            approval_status=approved_seeker
        ).count()

        # Distinct industries among approved companies — useful if you
        # want to show "across N sectors" instead of a hardcoded list.
        sectors = (
            CompanyProfile.objects
            .filter(approval_status=approved_company)
            .exclude(industry="")
            .values("industry")
            .distinct()
            .count()
        )

        return Response({
            "companies": companies,
            "candidates": candidates,
            "sectors": sectors,
        })


# accounts/views.py
class TalentPoolCheckView(APIView):
    """POST { email } → { exists: bool }"""
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exists = (
            User.objects
            .filter(email__iexact=email, user_type=User.UserType.JOB_SEEKER)
            .exists()
            and JobSeekerProfile.objects.filter(
                user__email__iexact=email
            ).exists()
        )
        return Response({"exists": exists})