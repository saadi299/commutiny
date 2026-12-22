from django.db import models


class GeocodeCache(models.Model):
    """Approximate coordinates for a postal code, so each code is looked up only once."""

    postal_code = models.CharField(max_length=7, unique=True)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    looked_up_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Geocode cache entry"
        verbose_name_plural = "Geocode cache"

    def __str__(self) -> str:
        return self.postal_code


class MatchingPreference(models.Model):
    """What a member wants to see on their Matches page. Without a row, the defaults apply."""

    DISTANCE_CHOICES = [(5, "5 km"), (10, "10 km"), (15, "15 km"), (25, "25 km"), (50, "50 km")]
    TOLERANCE_CHOICES = [
        (15, "15 minutes"),
        (30, "30 minutes"),
        (45, "45 minutes"),
        (60, "1 hour"),
    ]
    SHARED_DAY_CHOICES = [
        (0, "Any number"),
        (1, "At least 1"),
        (2, "At least 2"),
        (3, "At least 3"),
    ]

    profile = models.OneToOneField(
        "accounts.MemberProfile", on_delete=models.CASCADE, related_name="matching_preference"
    )
    max_distance_km = models.PositiveSmallIntegerField(
        choices=DISTANCE_CHOICES, null=True, blank=True
    )
    tolerance_minutes = models.PositiveSmallIntegerField(choices=TOLERANCE_CHOICES, default=30)
    min_shared_days = models.PositiveSmallIntegerField(choices=SHARED_DAY_CHOICES, default=0)

    def __str__(self) -> str:
        return f"Matching preferences of {self.profile}"

    @classmethod
    def for_member(cls, profile) -> "MatchingPreference":
        """The saved preferences, or an unsaved row holding the defaults."""
        return cls.objects.filter(profile=profile).first() or cls(profile=profile)


class MatchCache(models.Model):
    """One member's calculated match scores, so the Matches page need not recompute them.

    Only ids and numbers are stored. Who may actually be shown is checked again
    on every page view (see matching.services.ranked_matches).
    """

    profile = models.OneToOneField(
        "accounts.MemberProfile", on_delete=models.CASCADE, related_name="match_cache"
    )
    entries = models.JSONField(default=list)
    computed_at = models.DateTimeField()

    def __str__(self) -> str:
        return f"Cached matches of {self.profile}"
