# Home location from postal code

Roadmap: 5.1

## What it does
- `MemberProfile.home_lat` / `home_lng` (nullable) hold an **approximate** point for
  the member's postal code. They are never shown to anyone; matching uses them for
  distance only.
- `matching.geo.geocode_postal_code(code)` asks the free OpenStreetMap Nominatim
  search API (`country=ca`, a descriptive `User-Agent`, 10 s timeout), first for
  the full code and then for its 3-character area.
- A blank postal code returns `None` straight away, without a lookup.
- Every answer, including "not found", is stored in `matching.GeocodeCache`, so a
  code is looked up only once. Network or parsing errors return `None` and are not cached.
- The profile edit view calls `update_home_location(profile)` when the postal code changes.

## Settings
`GEOCODING_ENABLED` (env `DJANGO_GEOCODING_ENABLED`, default true). The test suite
turns it off in `conftest.py`; geo tests mock `requests.get`.

## Dependencies
Adds `requests` to `requirements.txt`.

## Tests
`matching/tests/test_geo.py`: caching, the 3-character fallback, network
errors, the disabled setting, a blank postal code, and the profile edit hook.
