"""Storing and forgetting calculated match scores (see MatchCache)."""

from datetime import timedelta

from django.utils import timezone

from matching.models import MatchCache

# Changes clear the cache at once; the time limit only covers what signals miss.
MAX_AGE = timedelta(hours=1)


def load(profile_id: int) -> list | None:
    """Stored entries, or None when there are none or they are too old."""
    row = MatchCache.objects.filter(
        profile_id=profile_id, computed_at__gt=timezone.now() - MAX_AGE
    ).first()
    return row.entries if row else None


def store(profile_id: int, entries: list) -> None:
    MatchCache.objects.update_or_create(
        profile_id=profile_id, defaults={"entries": entries, "computed_at": timezone.now()}
    )


def clear_member(profile_id: int) -> None:
    MatchCache.objects.filter(profile_id=profile_id).delete()


def clear_campus(campus_id: int | None) -> None:
    """Forget the matches of everyone on a campus: they may all include the changed member."""
    if campus_id is not None:
        MatchCache.objects.filter(profile__campus_id=campus_id).delete()


def clear_cross_organization() -> None:
    """Forget the matches of everyone who opted in to other organizations."""
    MatchCache.objects.filter(profile__cross_org=True).delete()


def clear_all() -> None:
    MatchCache.objects.all().delete()
