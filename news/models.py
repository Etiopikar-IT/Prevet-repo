from django.db import models
from django.utils.text import slugify
import uuid

class News(models.Model):
    class Category(models.TextChoices):
        CAREER = "CAREER", "Career"
        HIRING = "HIRING", "Hiring"
        TRENDS = "TRENDS", "Trends"
        PRODUCT = "PRODUCT", "Product"
        GENERAL = "GENERAL", "General"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
    )
    excerpt = models.CharField(
        max_length=300,
        blank=True,
        help_text="Short summary shown on the news list.",
    )
    body = models.TextField(
        help_text="Full article content. Plain text or Markdown.",
    )
    cover_image = models.ImageField(
        upload_to="news/covers/",
        blank=True,
        null=True,
    )
    external_url = models.URLField(
        blank=True,
        help_text="Optional external link (e.g. original article).",
    )
    is_published = models.BooleanField(
        default=True,
        help_text="Uncheck to hide this article from users.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "news"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

            # Ensure slug uniqueness
            base = self.slug
            counter = 1
            while News.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base}-{counter}"
                counter += 1

        super().save(*args, **kwargs)