# billing/models.py
from django.db import models
from django.utils import timezone
import uuid


class ApplicantPackage(models.Model):
    """
    Price + quota tier. 100 ETB → 20 applicants, 200 ETB → 40, etc.
    Editable in admin so pricing can change without redeploys.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    name = models.CharField(max_length=120)          # "Starter Pack"
    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="ETB")
    applicant_count = models.PositiveIntegerField()   # 20, 40, ...

    description = models.TextField(blank=True)

    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "price"]
        verbose_name = "Applicant Package"
        verbose_name_plural = "Applicant Packages"

    def __str__(self):
        return f"{self.name} — {self.applicant_count} applicants ({self.price} {self.currency})"


class PaymentMethod(models.Model):
    """
    Bank account / Telebirr / CBE Birr / etc. displayed to the company.
    """
    class Kind(models.TextChoices):
        BANK = "BANK", "Bank Transfer"
        TELEBIRR = "TELEBIRR", "Telebirr"
        CBEBIRR = "CBEBIRR", "CBE Birr"
        OTHER = "OTHER", "Other"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    kind = models.CharField(max_length=20, choices=Kind.choices)
    label = models.CharField(max_length=120)          # "CBE Bank"
    account_name = models.CharField(max_length=255)
    account_number = models.CharField(max_length=64, blank=True)
    instructions = models.TextField(blank=True)       # "Use your request ID as reference"

    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "label"]

    def __str__(self):
        return f"{self.label} ({self.get_kind_display()})"


class ApplicantRequest(models.Model):
    """
    A company's paid request for a number of applicants for one job.
    """
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PENDING_PAYMENT = "PENDING_PAYMENT", "Awaiting Payment"
        PENDING_REVIEW = "PENDING_REVIEW", "Receipt Under Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Short human-readable reference for bank transfer memo
    reference = models.CharField(max_length=24, unique=True, db_index=True)

    company = models.ForeignKey(
        "accounts.CompanyProfile",
        on_delete=models.CASCADE,
        related_name="applicant_requests",
    )
    # billings/models.py — ApplicantRequest
    job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.CASCADE,
        related_name="applicant_requests",
        null=True,
        blank=True,   # ← allow job-less requests
    )
    package = models.ForeignKey(
        ApplicantPackage,
        on_delete=models.PROTECT,
        related_name="requests",
    )

    # Snapshot the price/count at time of purchase (so later edits don't affect history)
    price_paid = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10)
    applicant_count = models.PositiveIntegerField()

    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="requests",
    )
    receipt = models.FileField(
        upload_to="billing/receipts/",
        blank=True,
        null=True,
    )


    requirements = models.TextField(
        blank=True,
        help_text="Free-text description of the ideal candidate.",
    )
    required_category = models.CharField(max_length=120, blank=True)
    required_sector = models.CharField(max_length=120, blank=True)
    required_role = models.CharField(max_length=200, blank=True)
    min_experience_level = models.CharField(
        max_length=30,
        blank=True,
        choices=[
            ("INTERN", "Intern"),
            ("JUNIOR", "Junior (0–2 yrs)"),
            ("MID", "Mid-level (3–5 yrs)"),
            ("SENIOR", "Senior (5–8 yrs)"),
            ("LEAD", "Lead / Staff (8+ yrs)"),
            ("PRINCIPAL", "Principal / Head"),
        ],
    )
    required_work_mode = models.CharField(
        max_length=20,
        blank=True,
        choices=[
            ("ON_SITE", "On-site"),
            ("HYBRID", "Hybrid"),
            ("REMOTE", "Remote"),
        ],
    )
    required_career_status = models.CharField(
        max_length=30,
        blank=True,
        choices=[
            ("ACTIVELY_LOOKING", "Actively looking"),
            ("OPEN", "Open to opportunities"),
            ("EXPLORING", "Exploring options"),
            ("NOT_LOOKING", "Not looking right now"),
            ("LAID_OFF", "Recently laid off"),
            ("RETURNING", "Returning to the workforce"),
        ],
    )
    required_location = models.CharField(max_length=255, blank=True)
    required_skills = models.TextField(
        blank=True,
        help_text="Comma-separated skills the candidate should have.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    rejection_reason = models.TextField(blank=True)

    # Which shortlisted applications were released to this company
    released_applicants = models.ManyToManyField(
        "accounts.JobSeekerProfile",
        blank=True,
        related_name="released_to_requests",
        help_text="Frozen at approval time so the same candidate isn't charged twice.",
    )

    reviewed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_applicant_requests",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"REQ-{str(uuid.uuid4()).split('-')[0].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} — {self.job.title} ({self.applicant_count})"