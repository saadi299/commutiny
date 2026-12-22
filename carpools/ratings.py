"""Star ratings between people who agreed to carpool."""

from django.db.models import Avg, Count, Q

from accounts.models import MemberProfile
from carpools.models import CarpoolRequest, Rating

# Fewer ratings than this are not shown, so nobody can work out who gave which.
MIN_RATINGS_SHOWN = 3


def can_rate(rater: MemberProfile, rated: MemberProfile) -> bool:
    """Only the two people of an accepted request may rate each other, also after leaving."""
    return CarpoolRequest.objects.filter(
        Q(sender=rater, receiver=rated) | Q(sender=rated, receiver=rater),
        status=CarpoolRequest.ACCEPTED,
    ).exists()


def ratings_of(profile_ids) -> dict[int, tuple[float, int]]:
    """{member id: (average stars, number of ratings)} for those with enough ratings."""
    rows = (
        Rating.objects.filter(rated__in=profile_ids)
        .order_by()
        .values("rated")
        .annotate(average=Avg("stars"), count=Count("pk"))
        .filter(count__gte=MIN_RATINGS_SHOWN)
    )
    return {r["rated"]: (round(r["average"], 1), r["count"]) for r in rows}
