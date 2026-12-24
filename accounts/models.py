from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.core.validators import MinValueValidator

import uuid


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")

        email = self.normalize_email(email)

        user = self.model(
            email=email,
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        return self.create_user(
            email=email,
            password=password,
            **extra_fields
        )


class User(AbstractBaseUser, PermissionsMixin):

    class UserType(models.TextChoices):
        COMPANY = "COMPANY", "Company"
        JOB_SEEKER = "JOB_SEEKER", "Job Seeker"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )


    email = models.EmailField(unique=True)

    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"

    def __str__(self):
        return self.email


class CompanyProfile(models.Model):

    class ApprovalStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )


    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="company_profile"
    )

    company_name = models.CharField(max_length=255)

    logo = models.ImageField(
        upload_to="companies/logos/",
        blank=True,
        null=True
    )

    banner = models.ImageField(
        upload_to="companies/banners/",
        blank=True,
        null=True,
        help_text="Optional cover image shown on the company's profile and jobs pages.",
    )

    description = models.TextField(
        blank=True
    )

    industry = models.CharField(
        max_length=150,
        blank=True
    )

    website = models.URLField(
        blank=True
    )

    phone = models.CharField(
        max_length=30,
        blank=True
    )

    address = models.TextField(
        blank=True
    )

    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.APPROVED,
    )

    rejection_reason = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.company_name

class JobSeekerProfile(models.Model):

    class ApprovalStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    class CareerStatus(models.TextChoices):
        ACTIVELY_LOOKING = "ACTIVELY_LOOKING", "Actively looking"
        OPEN = "OPEN", "Open to opportunities"
        EXPLORING = "EXPLORING", "Exploring options"
        NOT_LOOKING = "NOT_LOOKING", "Not looking right now"
        LAID_OFF = "LAID_OFF", "Recently laid off"
        RETURNING = "RETURNING", "Returning to the workforce"

    class ExperienceLevel(models.TextChoices):
        INTERN = "INTERN", "Intern"
        JUNIOR = "JUNIOR", "Junior (0–2 yrs)"
        MID = "MID", "Mid-level (3–5 yrs)"
        SENIOR = "SENIOR", "Senior (5–8 yrs)"
        LEAD = "LEAD", "Lead / Staff (8+ yrs)"
        PRINCIPAL = "PRINCIPAL", "Principal / Head"

    class WorkMode(models.TextChoices):
        ON_SITE = "ON_SITE", "On-site"
        HYBRID = "HYBRID", "Hybrid"
        REMOTE = "REMOTE", "Remote"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="job_seeker_profile",
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    profile_photo = models.ImageField(
        upload_to="job_seekers/photos/",
        blank=True,
        null=True,
    )
    banner = models.ImageField(
        upload_to="job_seekers/banners/",
        blank=True,
        null=True,
        help_text="Optional cover image shown on your profile page.",
    )

    phone = models.CharField(max_length=30, blank=True)
    telegram = models.CharField(
        max_length=100,
        blank=True,
        help_text="Telegram username or phone (e.g. @username).",
    )
    location = models.CharField(max_length=255, blank=True)

    professional_title = models.CharField(max_length=255, blank=True)

    # ---------- NEW: taxonomy & filters ----------
    category = models.CharField(
        max_length=120,
        blank=True,
        db_index=True,
        help_text="Top-level grouping, e.g. 'Technology & Product'.",
    )
    sector = models.CharField(
        max_length=120,
        blank=True,
        db_index=True,
        help_text="Sector inside the category, e.g. 'Technology'.",
    )
    role = models.CharField(
        max_length=200,
        blank=True,
        help_text="Closest matching role title.",
    )
    career_status = models.CharField(
        max_length=30,
        choices=CareerStatus.choices,
        blank=True,
        db_index=True,
    )
    experience_level = models.CharField(
        max_length=30,
        choices=ExperienceLevel.choices,
        blank=True,
        db_index=True,
    )
    work_mode = models.CharField(
        max_length=20,
        choices=WorkMode.choices,
        blank=True,
    )
    # ---------------------------------------------

    about = models.TextField(blank=True)

    skills = models.TextField(
        blank=True,
        help_text="Example: Python, Django, React, PostgreSQL",
    )
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)

    cv = models.FileField(
        upload_to="job_seekers/cvs/",
        blank=True,
        null=True,
    )

    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.APPROVED,
    )
    rejection_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "sector"]),
            models.Index(fields=["experience_level"]),
            models.Index(fields=["career_status"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Notification(models.Model):

    class NotificationType(models.TextChoices):
        JOB_STATUS_CHANGED = (
            "JOB_STATUS_CHANGED",
            "Job Status Changed",
        )

        APPLICATION_STATUS_CHANGED = (
            "APPLICATION_STATUS_CHANGED",
            "Application Status Changed",
        )

        PROFILE_APPROVED = (
            "PROFILE_APPROVED",
            "Profile Approved",
        )

        PROFILE_REJECTED = (
            "PROFILE_REJECTED",
            "Profile Rejected",
        )

        GENERAL = "GENERAL", "General"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )


    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
    )

    title = models.CharField(
        max_length=255,
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.title}"


class TeamMember(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    image = models.ImageField(
        upload_to="team/",
        blank=True,
        null=True,
    )

    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    role = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    display_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "first_name", "last_name"]
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.role}"




class FAQ(models.Model):
    class Category(models.TextChoices):
        GENERAL = "general", "General"
        JOB_SEEKERS = "job_seekers", "Job Seekers"
        EMPLOYERS = "employers", "Employers"
        ACCOUNT = "account", "Account & Billing"
        OTHER = "other", "Other"

    question = models.CharField(max_length=255)
    answer = models.TextField()

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
        db_index=True,
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Inactive FAQs are hidden from the public site.",
    )

    display_order = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Lower numbers appear first.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("display_order", "-created_at")
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
        indexes = [
            models.Index(fields=["is_active", "category", "display_order"]),
        ]

    def __str__(self):
        return self.question