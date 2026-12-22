# Match score

Roadmap: 5.6

## Formula (0–100)
| Part | Points |
|---|---|
| Shared commute days | 12 per day, at most 5 days = **60** |
| Closeness | **40** at 0 km, falling linearly to 0 at 25 km; unknown location = 0 |

`matching.services`:

| Function | Returns |
|---|---|
| `score_from(shared, km)` | the score from precomputed parts |
| `score_match(a, b)` | the score for two members |
| `ranked_matches(profile, limit=20)` | `Match(profile, score, distance_km, shared_days)` list, best first; zero scores dropped |

Ties are broken by distance, then id, so results are stable. Candidates come from
`candidates_for` with `prefetch_related("classes")`, so ranking uses a fixed number
of queries.

## Tests
`matching/tests/test_scoring.py`.

## Common ground bonus

Since 9.3, shared hobbies, program or department add up to 12 bonus points
(capped at 100). See [interest_matching.md](interest_matching.md).
