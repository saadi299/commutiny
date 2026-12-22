"""Fictional home locations for demo members (seed step, no internet needed)."""

import random
from decimal import Decimal
from math import asin, atan2, cos, degrees, radians, sin

from accounts.models import MemberProfile
from matching import cache
from matching.distance import EARTH_RADIUS_KM

SEED = 2026


def offset_point(lat: float, lng: float, km: float, bearing_deg: float) -> tuple[Decimal, Decimal]:
    """The point `km` away from (lat, lng) in direction `bearing_deg` (0 = north)."""
    d = km / EARTH_RADIUS_KM
    b = radians(bearing_deg)
    lat1, lng1 = radians(lat), radians(lng)
    lat2 = asin(sin(lat1) * cos(d) + cos(lat1) * sin(d) * cos(b))
    lng2 = lng1 + atan2(sin(b) * sin(d) * cos(lat1), cos(d) - sin(lat1) * sin(lat2))
    q = Decimal("0.000001")
    return Decimal(str(degrees(lat2))).quantize(q), Decimal(str(degrees(lng2))).quantize(q)


def seed_demo_home_locations(stdout) -> None:
    """Place each demo member 2-20 km from their campus, in a random direction."""
    rng = random.Random(SEED)  # noqa: S311 - demo data, not security
    members = list(
        MemberProfile.objects.filter(
            user__username__startswith="demo.student", campus__isnull=False, home_lat__isnull=True
        )
        .select_related("campus")
        .order_by("pk")
    )
    for m in members:
        m.home_lat, m.home_lng = offset_point(
            float(m.campus.lat), float(m.campus.lng), rng.uniform(2, 20), rng.uniform(0, 360)
        )
    MemberProfile.objects.bulk_update(members, ["home_lat", "home_lng"], batch_size=200)
    cache.clear_all()  # bulk changes send no signals
    stdout.write(f"  {len(members)} demo home locations set")
