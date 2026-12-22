"""Remembering how a member's matches changed since they were last calculated."""

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from accounts.models import MemberProfile
from matching.models import MatchChange, MatchSnapshot

SHOW_FOR = timedelta(days=14)
MIN_DIFFERENCE = 10  # smaller score changes are not worth mentioning


@transaction.atomic
def record_changes(profile, entries: list[list]) -> int:
    """Compare freshly calculated entries with the last ones; returns how many changed.

    The first calculation only sets the starting point.
    """
    now = {str(pk): score for pk, score, _, _ in entries}
    snapshot, first = MatchSnapshot.objects.select_for_update().get_or_create(
        profile=profile, defaults={"scores": now}
    )
    if first or snapshot.scores == now:
        return 0
    changed, scores = {}, dict(now)
    for key in snapshot.scores.keys() | now.keys():
        old, new = snapshot.scores.get(key), now.get(key)
        if old is None or new is None or abs(new - old) >= MIN_DIFFERENCE:
            changed[int(key)] = (old, new)
        else:
            scores[key] = old  # keep the old score, so small steps add up to a real change
    existing = MemberProfile.objects.filter(pk__in=changed).values_list("pk", flat=True)
    count = 0
    for pk in existing:
        old, new = changed[pk]
        MatchChange.objects.update_or_create(
            profile=profile,
            other_id=pk,
            defaults={"old_score": old, "new_score": new, "detected_at": timezone.now()},
        )
        count += 1
    if scores != snapshot.scores:
        snapshot.scores = scores
        snapshot.save()
    return count
