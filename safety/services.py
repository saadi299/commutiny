from django.db import transaction
from django.db.models import Q, QuerySet
from django.utils import timezone

from accounts.models import MemberProfile
from carpools.models import CarpoolMember, CarpoolRequest
from matching.cache import clear_member
from matching.services import candidates_for
from safety.models import Block


def known_to(member: MemberProfile) -> QuerySet[MemberProfile]:
    """People the member can report or block: current matches and anyone they had a request with."""
    return (
        MemberProfile.objects.filter(
            Q(pk__in=candidates_for(member).values("pk"))
            | Q(sent_requests__receiver=member)
            | Q(received_requests__sender=member)
            | Q(blocks_received__blocker=member)
        )
        .exclude(pk=member.pk)
        .select_related("user", "organization")
        .distinct()
    )


@transaction.atomic
def block(blocker: MemberProfile, blocked: MemberProfile) -> None:
    """Hide two members from each other, cancel their requests and end shared rides."""
    Block.objects.get_or_create(blocker=blocker, blocked=blocked)
    CarpoolRequest.pending_between(blocker, blocked).update(
        status=CarpoolRequest.CANCELLED, responded_at=timezone.now()
    )
    CarpoolMember.objects.filter(
        Q(carpool__driver=blocker, profile=blocked) | Q(carpool__driver=blocked, profile=blocker)
    ).delete()
    clear_member(blocker.pk)
    clear_member(blocked.pk)


def unblock(blocker: MemberProfile, blocked: MemberProfile) -> None:
    Block.objects.filter(blocker=blocker, blocked=blocked).delete()
    clear_member(blocker.pk)
    clear_member(blocked.pk)
