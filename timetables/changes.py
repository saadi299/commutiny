"""Noticing when a member's commute times really change.

Editing a course name, or a class in the middle of a day, changes nothing for
the people who share the ride. Only the first start and last end of a day count.
"""

from datetime import time

from django.db import transaction

from timetables.models import CommuteChange, CommuteSnapshot
from timetables.services import CommuteDay, commute_times


def _as_json(days: dict[int, CommuteDay]) -> dict[str, list[str]]:
    return {str(d): [c.arrive.isoformat(), c.leave.isoformat()] for d, c in days.items()}


@transaction.atomic
def detect_commute_changes(profile) -> list[CommuteChange]:
    """Compare with the last look, record each changed weekday, and remember the new times.

    The first look at a member only sets the starting point and reports nothing.
    """
    now = _as_json(commute_times(profile))
    snapshot, first_look = CommuteSnapshot.objects.select_for_update().get_or_create(
        profile=profile, defaults={"days": now}
    )
    if first_look or snapshot.days == now:
        return []
    changes = []
    for weekday in range(7):
        old, new = snapshot.days.get(str(weekday)), now.get(str(weekday))
        if old == new:
            continue
        old_arrive, old_leave = map(time.fromisoformat, old) if old else (None, None)
        new_arrive, new_leave = map(time.fromisoformat, new) if new else (None, None)
        changes.append(
            CommuteChange.objects.create(
                profile=profile,
                weekday=weekday,
                old_arrive=old_arrive,
                old_leave=old_leave,
                new_arrive=new_arrive,
                new_leave=new_leave,
            )
        )
    snapshot.days = now
    snapshot.save()
    return changes
