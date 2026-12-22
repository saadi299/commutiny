"""Weekly class blocks: when a member needs to be on campus."""

from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import MemberProfile
from organizations.models import Campus


class ClassBlock(models.Model):
    """One recurring weekly class for one member."""

    WEEKDAYS = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    profile = models.ForeignKey(MemberProfile, on_delete=models.CASCADE, related_name="classes")
    course_code = models.CharField(max_length=20)
    weekday = models.PositiveSmallIntegerField(choices=WEEKDAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    campus = models.ForeignKey(Campus, on_delete=models.CASCADE, related_name="classes")

    class Meta:
        ordering = ["weekday", "start_time"]

    def __str__(self) -> str:
        return (
            f"{self.course_code} {self.get_weekday_display()} "
            f"{self.start_time:%H:%M}-{self.end_time:%H:%M}"
        )

    def clean(self) -> None:
        super().clean()
        errors = {}
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            errors["end_time"] = "The class must end after it starts."
        if (
            self.campus_id
            and self.profile_id
            and self.campus.organization_id != self.profile.organization_id
        ):
            errors["campus"] = "Choose a campus of your own organization."
        if not errors and self.overlapping().exists():
            clash = self.overlapping().first()
            errors["start_time"] = f"This overlaps with {clash}."
        if errors:
            raise ValidationError(errors)

    def overlapping(self) -> models.QuerySet:
        """The member's other classes on the same day that overlap this one.

        Touching classes (one ends exactly when the next starts) do not overlap.
        """
        if not (self.profile_id and self.start_time and self.end_time and self.weekday is not None):
            return ClassBlock.objects.none()
        return (
            ClassBlock.objects.filter(
                profile_id=self.profile_id,
                weekday=self.weekday,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            )
            .exclude(pk=self.pk)
            .order_by("start_time")
        )


class CommuteSnapshot(models.Model):
    """A member's arrival and departure times when we last looked, to notice later changes."""

    profile = models.OneToOneField(
        MemberProfile, on_delete=models.CASCADE, related_name="commute_snapshot"
    )
    # {"0": ["09:00", "15:00"], ...}: weekday -> arrive, leave
    days = models.JSONField(default=dict)
    taken_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Commute of {self.profile} on {self.taken_at:%Y-%m-%d}"


class CommuteChange(models.Model):
    """One weekday on which a member's commute times changed. Empty times mean no classes."""

    profile = models.ForeignKey(
        MemberProfile, on_delete=models.CASCADE, related_name="commute_changes"
    )
    weekday = models.PositiveSmallIntegerField(choices=ClassBlock.WEEKDAYS)
    old_arrive = models.TimeField(null=True, blank=True)
    old_leave = models.TimeField(null=True, blank=True)
    new_arrive = models.TimeField(null=True, blank=True)
    new_leave = models.TimeField(null=True, blank=True)
    detected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-detected_at", "weekday"]

    def __str__(self) -> str:
        return f"{self.profile}: {self.summary}"

    @property
    def summary(self) -> str:
        day = self.get_weekday_display()
        if self.new_arrive is None:
            return f"no longer on campus on {day}"
        times = f"{self.new_arrive:%H:%M}–{self.new_leave:%H:%M}"
        if self.old_arrive is None:
            return f"now on campus on {day}, {times}"
        return f"{day} is now {times} (was {self.old_arrive:%H:%M}–{self.old_leave:%H:%M})"
