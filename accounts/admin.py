
from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminPasswordChangeForm, ReadOnlyPasswordHashField
from django.utils.html import format_html

from unfold.admin import ModelAdmin


from .models import User, CompanyProfile, JobSeekerProfile, Notification, TeamMember, FAQ



class UserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(
        label="Password",
        help_text=(
            "Raw passwords are not stored, so there is no way to see this "
            "user's password, but you can change the password using "
            '<a href="../password/">this form</a>.'
        ),
    )

    class Meta:
        model = User
        fields = "__all__"


class UserCreationForm(forms.ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(
        label="Password confirmation", widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = "__all__"

    def clean_password2(self):
        p1 = self.cleaned_data.get("password1")
        p2 = self.cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords don't match")
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm

    list_display = ("email", "user_type", "is_active", "is_staff", "created_at")
    list_filter = ("user_type", "is_active", "is_staff")
    search_fields = ("email",)
    ordering = ("-created_at",)

    readonly_fields = ("last_login", "created_at", "updated_at")

    fieldsets = (
        ("Account", {"fields": ("email", "password", "user_type")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Dates",
            {"fields": ("last_login", "created_at", "updated_at")},
        ),
    )

    add_fieldsets = (
        (
            "Account",
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "user_type",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )

@admin.register(CompanyProfile)
class CompanyProfileAdmin(ModelAdmin):
    list_display = (
        "company_name",
        "user",
        "industry",
        "approval_status",
        "created_at",
    )

    list_filter = (
        "approval_status",
        "industry",
    )

    search_fields = (
        "company_name",
        "user__email",
        "industry",
    )

    list_editable = (
        "approval_status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Company Information",
            {
                "fields": (
                    "user",
                    "company_name",
                    "logo",
                    "description",
                    "industry",
                    "website",
                    "phone",
                    "address",
                ),
            },
        ),
        (
            "Review",
            {
                "fields": (
                    "approval_status",
                    "rejection_reason",
                ),
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

@admin.register(JobSeekerProfile)
class JobSeekerProfileAdmin(ModelAdmin):
    list_display = (
        "first_name",
        "last_name",
        "user",
        "professional_title",
        "experience_level",
        "career_status",
        "location",
        "approval_status",
        "created_at",
    )

    list_filter = (
        "approval_status",
        "experience_level",
        "career_status",
        "work_mode",
        "category",
        "sector",
    )

    search_fields = (
        "first_name",
        "last_name",
        "user__email",
        "professional_title",
        "role",
        "sector",
        "category",
        "location",
    )

    list_editable = (
        "approval_status",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Personal Information",
            {
                "fields": (
                    "user",
                    "first_name",
                    "last_name",
                    "profile_photo",
                    "banner",
                    "phone",
                    "location",
                ),
            },
        ),
        (
            "Professional Information",
            {
                "fields": (
                    "professional_title",
                    "about",
                    "skills",
                    "education",
                    "experience",
                    "cv",
                ),
            },
        ),
        (
            "Matching & Preferences",
            {
                "fields": (
                    "category",
                    "sector",
                    "role",
                    "experience_level",
                    "career_status",
                    "work_mode",
                ),
                "description": (
                    "Used to filter candidates and match them to open roles. "
                    "These values come from the public talent-pool form and "
                    "can be corrected here if needed."
                ),
            },
        ),
        (
            "Review",
            {
                "fields": (
                    "approval_status",
                    "rejection_reason",
                ),
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = (
        "title",
        "user",
        "notification_type",
        "is_read",
        "created_at",
    )

    list_filter = (
        "notification_type",
        "is_read",
    )

    search_fields = (
        "title",
        "message",
        "user__email",
    )

    list_editable = (
        "is_read",
    )

    ordering = (
        "-created_at",
    )

    readonly_fields = (
        "created_at",
    )

    fieldsets = (
        (
            "Recipient",
            {
                "fields": (
                    "user",
                    "is_read",
                )
            },
        ),
        (
            "Notification",
            {
                "fields": (
                    "notification_type",
                    "title",
                    "message",
                )
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                ),
            },
        ),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(ModelAdmin):
    list_display = (
        "thumbnail",
        "full_name",
        "role",
        "is_active",
        "display_order",
        "created_at",
    )

    list_display_links = ("thumbnail", "full_name")

    list_filter = ("is_active",)

    list_editable = ("is_active", "display_order")

    search_fields = ("first_name", "last_name", "role")

    readonly_fields = (
        "preview",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Identity",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "role",
                ),
            },
        ),
        (
            "Profile",
            {
                "fields": (
                    "image",
                    "preview",
                    "description",
                ),
            },
        ),
        (
            "Visibility",
            {
                "fields": (
                    "is_active",
                    "display_order",
                ),
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    @admin.display(description="Photo")
    def thumbnail(self, obj):
        if not obj.image:
            return "—"
        return format_html(
            '<img src="{}" style="height:40px;width:40px;'
            'object-fit:cover;border-radius:9999px;" />',
            obj.image.url,
        )

    @admin.display(description="Name", ordering="first_name")
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    @admin.display(description="Preview")
    def preview(self, obj):
        if not obj.image:
            return "No image uploaded."
        return format_html(
            '<img src="{}" style="max-height:200px;'
            'border-radius:12px;" />',
            obj.image.url,
        )




@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = (
        "question",
        "category",
        "is_active",
        "display_order",
        "updated_at",
    )

    list_filter = ("is_active", "category")
    search_fields = ("question", "answer")
    list_editable = ("is_active", "display_order")
    ordering = ("display_order", "-created_at")

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            "Content",
            {
                "fields": (
                    "question",
                    "answer",
                    "category",
                )
            },
        ),
        (
            "Visibility",
            {
                "fields": (
                    "is_active",
                    "display_order",
                )
            },
        ),
        (
            "System Information",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )