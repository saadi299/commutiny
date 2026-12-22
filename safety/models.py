"""Keeping members safe: reports to the organization, and blocks between members."""

from django.db import models
from django.db.models import Q

from accounts.models import MemberProfile


class Block(models.Model):
    """`blocker` does not want to meet `blocked`. Works in both directions."""

    blocker = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name="blocks_made")
    blocked = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="blocks_received"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["blocker", "blocked"], name="unique_block"),
            models.CheckConstraint(condition=~Q(blocker=models.F("blocked")), name="no_self_block"),
        ]

    def __str__(self) -> str:
        return f"{self.blocker} blocked {self.blocked}"


class Report(models.Model):
    """A member telling their organization's admins about another member."""

    REASONS = [
        ("unsafe", "Unsafe driving"),
        ("harassment", "Harassment or rude behaviour"),
        ("fake", "Fake or misleading profile"),
        ("noshow", "Repeatedly did not show up"),
        ("other", "Something else"),
    ]
    OPEN = "open"
    REVIEWED = "reviewed"
    STATUS_CHOICES = [(OPEN, "Open"), (REVIEWED, "Reviewed")]

    # A report outlives its writer's account, but not the reported member's.
    reporter = models.ForeignKey(
        MemberProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="reports_made"
    )
    reported = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="reports_received"
    )
    reason = models.CharField(max_length=20, choices=REASONS)
    details = models.TextField(max_length=1000, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_reason_display()} ({self.status})"
