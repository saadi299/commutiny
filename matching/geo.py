"""Approximate location of a Canadian postal code (free OpenStreetMap Nominatim).

Results, including "not found", are cached in GeocodeCache. Any network or
parsing problem returns None: matching then simply skips the distance part.
Set GEOCODING_ENABLED = False to turn lookups off (the test suite does).
"""

import logging
from decimal import Decimal

import requests
from django.conf import settings

from core.validators import normalize_canadian_postal_code
from matching.models import GeocodeCache

logger = logging.getLogger(__name__)
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "Commutiny/1.0 (open-source carpool matching for Canadian campuses)"
TIMEOUT_SECONDS = 10


def _query(postal_code: str) -> tuple[Decimal, Decimal] | None:
    response = requests.get(
        NOMINATIM_URL,
        params={"postalcode": postal_code, "country": "ca", "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    results = response.json()
    if not results:
        return None
    return (
        Decimal(str(results[0]["lat"])).quantize(Decimal("0.000001")),
        Decimal(str(results[0]["lon"])).quantize(Decimal("0.000001")),
    )


def geocode_postal_code(code: str) -> tuple[Decimal, Decimal] | None:
    """(lat, lng) for a postal code, trying the full code then its 3-character area."""
    if not code:
        return None
    code = normalize_canadian_postal_code(code)
    cached = GeocodeCache.objects.filter(postal_code=code).first()
    if cached is not None:
        return (cached.lat, cached.lng) if cached.lat is not None else None
    if not getattr(settings, "GEOCODING_ENABLED", True):
        return None
    try:
        point = _query(code) or _query(code[:3])
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logger.warning("Geocoding %s failed: %s", code, exc)
        return None
    GeocodeCache.objects.create(
        postal_code=code, lat=point[0] if point else None, lng=point[1] if point else None
    )
    return point


def update_home_location(profile) -> None:
    """Fill profile.home_lat/home_lng from its postal code (None when unknown)."""
    point = geocode_postal_code(profile.home_postal_code)
    profile.home_lat, profile.home_lng = point if point else (None, None)
    profile.save(update_fields=["home_lat", "home_lng"])
