"""Demo carpools and requests between the fictional members (seed step)."""

from accounts.models import MemberProfile
from carpools.models import CarpoolRequest, Rating
from carpools.services import accept_request
from matching.services import ranked_matches

DEMO_TAGS = ("on_time,friendly", "on_time,good_chat", "friendly,safe_driver")


def seed_demo_carpools(stdout) -> None:
    """Give demo.student1 of each organization a carpool, an incoming and an outgoing request.

    Skips anyone who already has a request, so running it again adds nothing.
    """
    members = (
        MemberProfile.objects.filter(user__username__startswith="demo.student1@")
        .exclude(sent_requests__isnull=False)
        .exclude(received_requests__isnull=False)
        .select_related("user", "organization", "campus")
        .order_by("pk")
    )
    carpools = requests = 0
    for member in members:
        # People who share a day first, so the demo carpools make sense.
        ranked = sorted(ranked_matches(member), key=lambda m: not m.shared_days)
        matches = [m.profile for m in ranked]
        riders = [p for p in matches if p.role == MemberProfile.ROLE_RIDER]
        for rider in riders[:2]:
            accept_request(
                CarpoolRequest.objects.create(
                    sender=rider, receiver=member, message="Could I ride with you?"
                )
            )
        carpools += bool(riders)
        others = [p for p in matches if p not in riders[:2]]
        if others:
            CarpoolRequest.objects.create(
                sender=others[0], receiver=member, message="Want to share the drive?"
            )
        if len(others) > 1:
            CarpoolRequest.objects.create(sender=member, receiver=others[1])
        if others:
            raters = [p for p in matches if p != others[0]][:3]
            Rating.objects.bulk_create(
                Rating(rater=rater, rated=others[0], stars=stars, tags=tags)
                for rater, stars, tags in zip(raters, (5, 4, 5), DEMO_TAGS, strict=False)
            )
        requests += min(len(others), 2)
    stdout.write(f"  {carpools} demo carpools and {requests} pending requests created")
