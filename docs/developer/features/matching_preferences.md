# Matching preferences

Roadmap: 5.12

`/matches/preferences/` edits the member's `MatchingPreference`:

| Field | Default | Effect |
|---|---|---|
| `max_distance_km` | none | hide members farther away, or with no known location |
| `tolerance_minutes` | 30 | how far apart arriving and leaving times may be |
| `min_shared_days` | 0 | hide members with fewer shared days |

Without a row, `MatchingPreference.for_member()` returns the defaults. The
settings change only the member's own Matches page.

Tests: `matching/tests/test_filters_and_preferences.py`.
