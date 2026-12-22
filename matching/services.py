"""Who a member can be matched with: their own organization, plus others only by opt-in."""

from collections import defaultdict
from dataclasses import dataclass, field

from django.db.models import Max, Min, Q, QuerySet
from django.utils import timezone

from accounts.models import MemberProfile
from carpools.ratings import ratings_of
from matching import cache
from matching.changes import SHOW_FOR, record_changes
from matching.distance import distance_between, haversine_km
from matching.interests import icebreaker, interest_points
from matching.models import MatchChange, MatchingPreference
from matching.schedule import shared_days, shared_days_from
from organizations.models import Campus
from safety.models import Block
from timetables.models import ClassBlock
from timetables.services import WEEKDAY_NAMES, CommuteDay, commute_times

COMPATIBLE_ROLES = {
    MemberProfile.ROLE_RIDER: [MemberProfile.ROLE_DRIVER, MemberProfile.ROLE_BOTH],
    MemberProfile.ROLE_DRIVER: [MemberProfile.ROLE_RIDER, MemberProfile.ROLE_BOTH],
    MemberProfile.ROLE_BOTH: [
        MemberProfile.ROLE_RIDER,
        MemberProfile.ROLE_DRIVER,
        MemberProfile.ROLE_BOTH,
    ],
}


NEARBY_CAMPUS_KM = 5  # e.g. two downtown universities a short walk or ride apart


def nearby_campuses(campus: Campus) -> list[int]:
    """Ids of other organizations' campuses close enough to share a ride to."""
    others = Campus.objects.filter(organization__allow_cross_org=True).exclude(
        organization_id=campus.organization_id
    )
    return [
        c.pk
        for c in others
        if haversine_km(campus.lat, campus.lng, c.lat, c.lng) <= NEARBY_CAMPUS_KM
    ]


def candidates_for(profile: MemberProfile) -> QuerySet[MemberProfile]:
    """Verified members of the same organization and campus with a compatible role.

    When the member and their organization opted in, also members who opted in at
    campuses of other participating organizations nearby. People who blocked,
    or were blocked by, the member are left out.
    """
    if profile.campus_id is None:
        return MemberProfile.objects.none()
    reachable = Q(organization=profile.organization, campus_id=profile.campus_id)
    if profile.matches_across_organizations:
        reachable |= Q(
            cross_org=True,
            organization__allow_cross_org=True,
            organization__is_active=True,
            campus__in=nearby_campuses(profile.campus),
        ) & ~Q(organization=profile.organization)
    return (
        MemberProfile.objects.filter(
            reachable,
            is_verified=True,
            role__in=COMPATIBLE_ROLES[profile.role],
        )
        .exclude(pk=profile.pk)
        .exclude(pk__in=Block.objects.filter(blocker=profile).values("blocked"))
        .exclude(pk__in=Block.objects.filter(blocked=profile).values("blocker"))
        .select_related("user", "campus", "organization")
    )


MAX_DISTANCE_KM = 25
SCHEDULE_POINTS_PER_DAY = 12  # 5 shared days = 60 points
DISTANCE_POINTS = 40


@dataclass
class Match:
    """One ranked match: the other member plus why they fit."""

    profile: MemberProfile
    score: int
    distance_km: float | None
    shared_days: list[int] = field(default_factory=list)
    rating: tuple[float, int] | None = None  # (average stars, how many)
    icebreaker: str = ""

    @property
    def shared_day_names(self) -> list[str]:
        return [WEEKDAY_NAMES[d] for d in self.shared_days]


def score_from(shared: list[int], distance_km: float | None) -> int:
    """0-100: up to 60 for shared days (12 each) and up to 40 for closeness."""
    schedule = min(len(shared), 5) * SCHEDULE_POINTS_PER_DAY
    if distance_km is None:
        closeness = 0.0
    else:
        closeness = DISTANCE_POINTS * max(0.0, 1 - distance_km / MAX_DISTANCE_KM)
    return round(schedule + closeness)


def score_match(a: MemberProfile, b: MemberProfile) -> int:
    return with_interests(score_from(shared_days(a, b), distance_between(a, b)), a, b)


def with_interests(score: int, a: MemberProfile, b: MemberProfile) -> int:
    """Add the common-ground bonus to a score that already shows a real fit."""
    if score <= 0:
        return score
    return min(100, score + interest_points(a, b))


def score_parts(shared: list[int], distance_km: float | None) -> tuple[int, int]:
    """(schedule points, distance points) that add up to the score."""
    schedule = score_from(shared, None)
    return schedule, score_from(shared, distance_km) - schedule


def _commute_days_by_member(members: QuerySet[MemberProfile]) -> dict[int, dict[int, CommuteDay]]:
    """Commute days of many members in one query: the database finds first start and last end."""
    rows = (
        ClassBlock.objects.filter(profile__in=members.values("pk"))
        .order_by()
        .values_list("profile_id", "weekday")
        .annotate(Min("start_time"), Max("end_time"))
    )
    days: dict[int, dict[int, CommuteDay]] = defaultdict(dict)
    for profile_id, weekday, arrive, leave in rows:
        days[profile_id][weekday] = CommuteDay(weekday, arrive, leave)
    return days


def calculate_entries(profile: MemberProfile) -> list[list]:
    """[[member id, score, km, shared weekdays], ...] best first, within the preferences.

    Reads only coordinates and commute times, never whole members, so it stays
    quick on a large campus. Four queries, however many candidates there are.
    """
    preference = MatchingPreference.for_member(profile)
    mine = commute_times(profile)
    candidates = (
        candidates_for(profile)
        .select_related(None)
        .only("home_lat", "home_lng", "program", "department", "hobbies")
    )
    theirs = _commute_days_by_member(candidates)
    entries = []
    for other in candidates:
        shared = shared_days_from(mine, theirs.get(other.pk, {}), preference.tolerance_minutes)
        km = distance_between(profile, other)
        score = with_interests(score_from(shared, km), profile, other)
        too_far = preference.max_distance_km is not None and (
            km is None or km > preference.max_distance_km
        )
        if score > 0 and not too_far and len(shared) >= preference.min_shared_days:
            entries.append([other.pk, score, km, shared])
    entries.sort(key=lambda e: (-e[1], e[2] if e[2] is not None else 1e9, e[0]))
    return entries


def match_entries(profile: MemberProfile) -> list[list]:
    """calculate_entries(), remembered until something it depends on changes."""
    entries = cache.load(profile.pk)
    if entries is None:
        entries = calculate_entries(profile)
        cache.store(profile.pk, entries)
        record_changes(profile, entries)
    return entries


def ranked_matches(
    profile: MemberProfile,
    limit: int = 20,
    *,
    day: int | None = None,
    max_km: int | None = None,
    role: str | None = None,
) -> list[Match]:
    """Best candidates first, optionally filtered; zero scores dropped.

    Scores may come from the cache, but who is allowed is read fresh each time,
    so someone who left, changed campus or is no longer verified never appears.
    """
    allowed_qs = candidates_for(profile)
    if role:
        allowed_qs = allowed_qs.filter(role__in=[role, MemberProfile.ROLE_BOTH])
    allowed = set(allowed_qs.values_list("pk", flat=True))
    chosen = [
        (pk, score, km, days)
        for pk, score, km, days in match_entries(profile)
        if pk in allowed
        and (day is None or day in days)
        and (max_km is None or (km is not None and km <= max_km))
    ][:limit]
    members = candidates_for(profile).in_bulk([entry[0] for entry in chosen])
    ratings = ratings_of(members)
    return [
        Match(members[pk], score, km, days, ratings.get(pk), icebreaker(profile, members[pk]))
        for pk, score, km, days in chosen
        if pk in members
    ]


def match_with(profile: MemberProfile, other: MemberProfile) -> Match:
    """How well two members fit, using the first member's own time tolerance."""
    tolerance = MatchingPreference.for_member(profile).tolerance_minutes
    shared = shared_days(profile, other, tolerance)
    km = distance_between(profile, other)
    rating = ratings_of([other.pk]).get(other.pk)
    score = with_interests(score_from(shared, km), profile, other)
    return Match(other, score, km, shared, rating, icebreaker(profile, other))


def recent_changes(profile: MemberProfile) -> list[MatchChange]:
    """Changes of the last two weeks, only about people the member may still see."""
    return list(
        MatchChange.objects.filter(
            profile=profile,
            detected_at__gt=timezone.now() - SHOW_FOR,
            other__in=candidates_for(profile).values("pk"),
        ).select_related("other__user")
    )
