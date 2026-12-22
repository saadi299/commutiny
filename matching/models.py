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


class MatchChange(models.Model):
    """How a member's match with one other person last changed."""

    profile = models.ForeignKey(
        "accounts.MemberProfile", on_delete=models.CASCADE, related_name="match_changes"
    )
    other = models.ForeignKey("accounts.MemberProfile", on_delete=models.CASCADE, related_name="+")
    # Empty means "was not a match" (old) or "is no longer a match" (new).
    old_score = models.PositiveSmallIntegerField(null=True, blank=True)
    new_score = models.PositiveSmallIntegerField(null=True, blank=True)
    detected_at = models.DateTimeField()

    class Meta:
        ordering = ["-detected_at", "-new_score"]
        constraints = [
            models.UniqueConstraint(fields=["profile", "other"], name="unique_match_change")
        ]

    def __str__(self) -> str:
        return f"{self.profile} and {self.other}: {self.old_score} to {self.new_score}"

    @property
    def kind(self) -> str:
        if self.old_score is None:
            return "new"
        if self.new_score is None:
            return "gone"
        return "better" if self.new_score > self.old_score else "weaker"


class MatchSnapshot(models.Model):
    """The match scores a member had when last calculated, to notice what changed since."""

    profile = models.OneToOneField(
        "accounts.MemberProfile", on_delete=models.CASCADE, related_name="match_snapshot"
    )
    scores = models.JSONField(default=dict)  # {"<member id>": score}

    def __str__(self) -> str:
        return f"Match scores of {self.profile}"
