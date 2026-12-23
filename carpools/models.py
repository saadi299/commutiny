"""Carpool requests between matched members."""

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from accounts.models import MemberProfile


class CarpoolRequest(models.Model):
    """One member asking another to carpool."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ACCEPTED, "Accepted"),
        (DECLINED, "Declined"),
        (CANCELLED, "Cancelled"),
    ]

    sender = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="sent_requests"
    )
    receiver = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="received_requests"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    message = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.sender} → {self.receiver} ({self.status})"

    def clean(self) -> None:
        super().clean()
        if not (self.sender_id and self.receiver_id):
            return
        if self.sender_id == self.receiver_id:
            raise ValidationError("You cannot send a carpool request to yourself.")
        if not self.sender.may_carpool_with(self.receiver):
            raise ValidationError("Carpool requests are only possible inside your organization.")
        if (
            self.status == self.PENDING
            and self.pending_between(self.sender, self.receiver).exclude(pk=self.pk).exists()
        ):
            raise ValidationError("There is already a pending request between you two.")

    @classmethod
    def pending_between(cls, a: MemberProfile, b: MemberProfile) -> models.QuerySet:
        """Pending requests between two members, in either direction."""
        return cls.objects.filter(
            Q(sender=a, receiver=b) | Q(sender=b, receiver=a), status=cls.PENDING
        )


class Carpool(models.Model):
    """A driver and the riders who share their car to one campus."""

    DEFAULT_SEATS = 3
    MAX_SEATS = 7

    campus = models.ForeignKey(
        "organizations.Campus", on_delete=models.CASCADE, related_name="carpools"
    )
    driver = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="driven_carpools"
    )
    seats = models.PositiveSmallIntegerField(
        default=DEFAULT_SEATS,
        validators=[MinValueValidator(1), MaxValueValidator(MAX_SEATS)],
        help_text="Seats for riders, not counting the driver.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.driver.first_name}'s carpool to {self.campus.name}"


class CarpoolMember(models.Model):
    """A rider in a carpool."""

    carpool = models.ForeignKey(Carpool, on_delete=models.CASCADE, related_name="members")
    profile = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="carpool_memberships"
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["joined_at"]
        constraints = [
            models.UniqueConstraint(fields=["carpool", "profile"], name="unique_carpool_member")
        ]

    def __str__(self) -> str:
        return f"{self.profile} in {self.carpool}"


class Rating(models.Model):
    """How one carpool partner rated another. Rating again replaces the first one."""

    STARS = [
        (5, "5 stars: great"),
        (4, "4 stars"),
        (3, "3 stars"),
        (2, "2 stars"),
        (1, "1 star: poor"),
    ]

    rater = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name="ratings_given")
    rated = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="ratings_received"
    )
    stars = models.PositiveSmallIntegerField(choices=STARS)
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated tag keys.")
    comment = models.CharField(max_length=300, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["rater", "rated"], name="unique_rating")]

    def __str__(self) -> str:
        return f"{self.rater} rated {self.rated}: {self.stars}"
