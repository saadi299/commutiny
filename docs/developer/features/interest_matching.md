# Interest-based matching and icebreakers

Roadmap: 9.3

## What it does

- Members who share hobbies, a program or a department get a small bonus on
  their match score.
- Matches and the match page show an icebreaker such as
  *"You both like chess and hiking."*

## Scoring

`matching/interests.py`:

| Common ground | Points |
| --- | --- |
| Each shared hobby | +3, at most +9 |
| Same program | +3 |
| Same department (when the program differs) | +2 |

`matching.services.with_interests(score, a, b)` adds the bonus only when the
base score (shared days and distance) is above zero, and caps the total at 100.
So interests can reorder good matches but never create a match on their own.
It is used by `calculate_entries` (cached results), `score_match` and
`match_with`.

The match page shows the bonus as **Common ground** next to shared days and
distance.

## Icebreaker

`icebreaker(a, b)` returns one line, or `""`:

1. Shared hobbies (up to three), plus the program if it is the same.
2. Otherwise the same program, then the same department.

`Match.icebreaker` carries it to templates (`data-testid="icebreaker"`).

## Tests

`matching/tests/test_interests.py`.
