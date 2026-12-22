# Cached match results and faster queries

Roadmap: 5.10, 5.11

## How it works
`match_entries()` returns `[id, score, km, shared days]` per match from
`MatchCache`, or calls `calculate_entries()` and stores the result.
`calculate_entries()` uses four queries for any number of candidates: the
database works out each member's first start and last end per weekday, and no
whole member or class is loaded.

## When the cache is cleared
`matching/signals.py` clears it at once when:

| Change | Cleared for |
|---|---|
| a class is added, edited or deleted | everyone on that member's campus |
| a profile is saved | the member and everyone on their campus |
| preferences are saved | the member |

Entries also expire after one hour. `bulk_create` and `queryset.update` send no
signals, so code using them calls `matching.cache.clear_all()`.

## Privacy
The cache only holds ids and numbers. `ranked_matches()` checks who is allowed
on every view, so an old entry can never show someone who left or is no longer
verified.

Tests: `matching/tests/test_cache.py`.
