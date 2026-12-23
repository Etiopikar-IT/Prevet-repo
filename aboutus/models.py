from django.db import models


class VetHabeshaProfile(models.Model):
    """
    Singleton-style profile for Vet-Habesha.
    Holds the About content and the promotion video shown on the public site.
    """

    about_title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Short headline shown above the about text (e.g. 'Who we are').",
    )
    about_text = models.TextField(
        blank=True,
        help_text="Main paragraph(s) about Vet-Habesha.",
    )

    promo_video = models.FileField(
        upload_to="vet_habesha/videos/",
        blank=True,
        null=True,
        help_text="Upload the promotion video (MP4/WebM recommended).",
    )
    promo_video_poster = models.ImageField(
        upload_to="vet_habesha/video_posters/",
        blank=True,
        null=True,
        help_text="Optional poster image shown before the video plays.",
    )
    promo_video_caption = models.CharField(
        max_length=200,
        blank=True,
        help_text="Short caption for the promo video (optional).",
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Only the active profile is returned by the public API.",
    )

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Vet-Habesha Profile"
        verbose_name_plural = "Vet-Habesha Profile"
        ordering = ["-updated_at"]

    def __str__(self):
        return self.about_title or "Vet-Habesha Profile"

    def save(self, *args, **kwargs):
        if self.is_active:
            VetHabeshaProfile.objects.exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class Partner(models.Model):
    """
    A partner company shown in the Hero / About section.
    """
    name = models.CharField(
        max_length=150,
        help_text="Company name shown under/next to the logo.",
    )
    logo = models.ImageField(
        upload_to="vet_habesha/partners/",
        blank=True,
        null=True,
        help_text="Partner logo (PNG with transparent background recommended).",
    )
    website = models.URLField(
        blank=True,
        help_text="Optional link to the partner's website.",
    )
    tagline = models.CharField(
        max_length=200,
        blank=True,
        help_text="Short tagline or sector label (optional).",
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers appear first.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Only active partners are returned by the public API.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Partner"
        verbose_name_plural = "Partners"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name