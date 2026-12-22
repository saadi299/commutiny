"""Map data for the Matches and Carpools pages.

Only rough areas ever reach the browser: home points are rounded to two
decimal places (about one kilometre) and drawn as wide circles, never pins.
"""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal
from typing import Any

from accounts.models import MemberProfile

# Two decimals is about 1.1 km north-south; circles are wider than that.
AREA_DECIMALS = 2
AREA_RADIUS_M = 1500


def approximate(lat: Decimal | float | None, lng: Decimal | float | None) -> list[float] | None:
    """A rough point for a home location, or None when it is unknown."""
    if lat is None or lng is None:
        return None
    return [round(float(lat), AREA_DECIMALS), round(float(lng), AREA_DECIMALS)]


def campus_point(campus: Any) -> dict[str, Any] | None:
    if campus is None or campus.lat is None or campus.lng is None:
        return None
    return {"name": campus.name, "point": [float(campus.lat), float(campus.lng)]}


def _person(profile: MemberProfile, **extra: Any) -> dict[str, Any] | None:
    point = approximate(profile.home_lat, profile.home_lng)
    if point is None:
        return None
    return {"id": profile.pk, "name": profile.first_name, "point": point, **extra}


def match_map(member: MemberProfile, matches: Iterable[Any]) -> dict[str, Any]:
    """Campus, your own rough area and each match's rough area with its score."""
    people = [_person(m.profile, score=m.score) for m in matches]
    return {
        "campus": campus_point(member.campus),
        "me": approximate(member.home_lat, member.home_lng),
        "people": [p for p in people if p],
        "radius": AREA_RADIUS_M,
    }


def carpool_map(member: MemberProfile, carpool: Any) -> dict[str, Any]:
    """Campus and the rough area of everyone in one carpool except you."""
    everyone = [carpool.driver, *(m.profile for m in carpool.members.all())]
    people = [
        _person(p, role="driver" if p.pk == carpool.driver_id else "rider")
        for p in everyone
        if p.pk != member.pk
    ]
    return {
        "campus": campus_point(carpool.campus),
        "me": approximate(member.home_lat, member.home_lng),
        "people": [p for p in people if p],
        "radius": AREA_RADIUS_M,
    }
