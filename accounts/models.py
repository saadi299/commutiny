"""Member profiles: the link between a login account and an organization."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.interests import hobby_list
from core.validators import normalize_canadian_postal_code, validate_canadian_postal_code
from organizations.models import Campus, Organization


class MemberProfile(models.Model):
    """Everything Commutiny knows about one member, besides their login."""

    ROLE_RIDER = "rider"
    ROLE_DRIVER = "driver"
    ROLE_BOTH = "both"
    ROLE_CHOICES = [
        (ROLE_RIDER, "Rider"),
        (ROLE_DRIVER, "Driver"),
        (ROLE_BOTH, "Rider or driver"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="members")
    campus = models.ForeignKey(
        Campus, on_delete=models.SET_NULL, null=True, blank=True, related_name="members"
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_RIDER)
    home_postal_code = models.CharField(
        max_length=7, blank=True, validators=[validate_canadian_postal_code]
    )
    home_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    home_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    program = models.CharField(max_length=80, blank=True)
    department = models.CharField(max_length=80, blank=True)
    hobbies = models.CharField(max_length=300, blank=True)
    is_verified = models.BooleanField(default=False)
    cross_org = models.BooleanField(
        "match me with nearby organizations",
        default=False,
        help_text="People there who also said yes can see you as a match, and you them.",
    )
    is_org_admin = models.BooleanField(
        "organization admin",
        default=False,
        help_text="Can see members and reports, and manage campuses, of their organization.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self) -> str:
        return f"{self.user.get_username()} ({self.organization.code})"

    def save(self, *args, **kwargs) -> None:
        if self.home_postal_code:
            self.home_postal_code = normalize_canadian_postal_code(self.home_postal_code)
        super().save(*args, **kwargs)

    @property
    def matches_across_organizations(self) -> bool:
        """Both the member and their organization said yes."""
        return self.cross_org and self.organization.allow_cross_org

    def may_carpool_with(self, other: "MemberProfile") -> bool:
        """Same organization, or both sides opted in to matching across organizations."""
        return self.organization_id == other.organization_id or (
            self.matches_across_organizations and other.matches_across_organizations
        )

    @property
    def postal_area(self) -> str:
        """First three characters of the postal code: the only part others see."""
        return self.home_postal_code[:3] if self.home_postal_code else ""

    @property
    def hobby_list(self) -> list[str]:
        return hobby_list(self.hobbies)

    @property
    def first_name(self) -> str:
        """Friendly display name used on match pages (never the email)."""
        return self.user.first_name or "Member"

    def clean(self) -> None:
        super().clean()
        if (
            self.campus_id
            and self.organization_id
            and self.campus.organization_id != self.organization_id
        ):
            raise ValidationError({"campus": "Choose a campus of your own organization."})
