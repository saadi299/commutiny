"""What happens when a carpool request is accepted."""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from accounts.models import MemberProfile
from carpools.models import Carpool, CarpoolMember, CarpoolRequest
from matching.schedule import shared_days_from
from timetables.services import WEEKDAY_NAMES, commute_days

CAN_DRIVE = {MemberProfile.ROLE_DRIVER, MemberProfile.ROLE_BOTH}


class CannotAccept(Exception):
    """The request cannot become a carpool (the message explains why)."""


def choose_driver(req: CarpoolRequest) -> tuple[MemberProfile, MemberProfile]:
    """(driver, rider) for a request: the receiver drives if they can, else the sender."""
    if req.receiver.role in CAN_DRIVE:
        return req.receiver, req.sender
    if req.sender.role in CAN_DRIVE:
        return req.sender, req.receiver
    raise CannotAccept("Neither of you can drive, so this cannot become a carpool.")


@transaction.atomic
def accept_request(req: CarpoolRequest) -> Carpool:
    """Accept the request and add the rider to the driver's carpool (created if needed)."""
    driver, rider = choose_driver(req)
    campus = driver.campus or rider.campus
    Carpool.objects.get_or_create(driver=driver, campus=campus)
    # Lock the carpool so two riders accepted at once cannot both take the last seat.
    carpool = Carpool.objects.select_for_update().get(driver=driver, campus=campus)
    riders = set(carpool.members.values_list("profile_id", flat=True))
    if rider.pk not in riders:
        if len(riders) >= carpool.seats:
            raise CannotAccept(f"{driver.first_name}'s carpool is full, so nobody can join it now.")
        CarpoolMember.objects.create(carpool=carpool, profile=rider)
    req.status = CarpoolRequest.ACCEPTED
    req.responded_at = timezone.now()
    req.save(update_fields=["status", "responded_at"])
    return carpool


def carpools_for(member: MemberProfile):
    """Carpools the member drives or rides in, with people and classes prefetched."""
    return (
        Carpool.objects.filter(Q(driver=member) | Q(members__profile=member))
        .distinct()
        .select_related("campus", "driver__user")
        .prefetch_related("driver__classes", "members__profile__user", "members__profile__classes")
        .order_by("-created_at")
    )


@transaction.atomic
def set_seats(carpool: Carpool, seats: int) -> bool:
    """Change the number of rider seats. False when more riders than that already joined."""
    carpool = Carpool.objects.select_for_update().get(pk=carpool.pk)
    if seats < carpool.members.count():
        return False
    carpool.seats = seats
    carpool.save(update_fields=["seats"])
    return True


def shared_weekdays(carpool: Carpool) -> list[int]:
    """Weekdays on which every rider shares the driver's commute."""
    driver_days = commute_days(carpool.driver.classes.all())
    days = set(driver_days)
    for m in carpool.members.all():
        days &= set(shared_days_from(driver_days, commute_days(m.profile.classes.all())))
    return sorted(days)


def weekday_names(days: list[int]) -> list[str]:
    return [WEEKDAY_NAMES[d] for d in days]
