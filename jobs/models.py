from django.db import models

from accounts.models import (
    CompanyProfile,
    JobSeekerProfile,
    Notification,
)


class Job(models.Model):

    class EmploymentType(models.TextChoices):
        FULL_TIME = "FULL_TIME", "Full Time"
        PART_TIME = "PART_TIME", "Part Time"
        CONTRACT = "CONTRACT", "Contract"
        TEMPORARY = "TEMPORARY", "Temporary"
        INTERNSHIP = "INTERNSHIP", "Internship"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PENDING = "PENDING", "Pending Review"
        PUBLISHED = "PUBLISHED", "Published"
        CLOSED = "CLOSED", "Closed"
        REJECTED = "REJECTED", "Rejected"

    company = models.ForeignKey(
        CompanyProfile,
        on_delete=models.CASCADE,
        related_name="jobs",
    )

    title = models.CharField(
        max_length=255,
    )

    description = models.TextField()

    requirements = models.TextField()

    responsibilities = models.TextField(
        blank=True,
    )

    location = models.CharField(
        max_length=255,
        blank=True,
    )

    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
    )

    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
    )

    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
    )

    salary_currency = models.CharField(
        max_length=10,
        default="USD",
    )

    application_deadline = models.DateField(
        blank=True,
        null=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    rejection_reason = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def save(self, *args, **kwargs):
        old_job = None

        if self.pk:
            old_job = Job.objects.get(pk=self.pk)

        super().save(*args, **kwargs)

        if old_job and old_job.status != self.status:
            Notification.objects.create(
                user=self.company.user,
                notification_type=(
                    Notification.NotificationType.JOB_STATUS_CHANGED
                ),
                title="Job Status Updated",
                message=(
                    f'Your job "{self.title}" status has changed '
                    f'from "{old_job.get_status_display()}" '
                    f'to "{self.get_status_display()}".'
                ),
            )

    def __str__(self):
        return self.title


class JobApplication(models.Model):

    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        REVIEWING = "REVIEWING", "Reviewing"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        INTERVIEW = "INTERVIEW", "Interview"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    job_seeker = models.ForeignKey(
        JobSeekerProfile,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    cover_letter = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job", "job_seeker"],
                name="unique_job_application",
            )
        ]

    def save(self, *args, **kwargs):
        old_application = None

        if self.pk:
            old_application = JobApplication.objects.get(
                pk=self.pk
            )

        super().save(*args, **kwargs)

        if (
            old_application
            and old_application.status != self.status
        ):
            Notification.objects.create(
                user=self.job_seeker.user,
                notification_type=(
                    Notification.NotificationType.APPLICATION_STATUS_CHANGED
                ),
                title="Application Status Updated",
                message=(
                    f'Your application for "{self.job.title}" '
                    f'has changed from '
                    f'"{old_application.get_status_display()}" '
                    f'to "{self.get_status_display()}".'
                ),
            )

    def __str__(self):
        return f"{self.job_seeker} → {self.job}"