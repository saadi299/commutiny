# Reshuffle: reacting to timetable changes

Roadmap: 7.3, 7.4, 7.5, 7.7, 7.8

| Part | Where | What it does |
|---|---|---|
| Detect changes | `timetables/changes.py` | compares commute times with `CommuteSnapshot` and stores a `CommuteChange` per changed weekday |
| Recalculate | `matching/services.py`, `matching/signals.py` | a change clears the cached matches, the next view recalculates |
| What changed | `matching/changes.py`, `/matches/changes/` | compares scores with `MatchSnapshot` and stores one `MatchChange` per person |
| Carpools still fit | `carpools/services.py` | **My carpools** warns when a driver and rider share no day, and lists partners' changes |
| Nightly command | `python manage.py reshuffle` | does all of the above for everyone and deletes changes older than two weeks |

The first look at a member only sets the starting point. Score changes under 10
points are not reported. Changing your own preferences is not reported either.

Everything also updates when a member opens the page, so the app works without
the nightly command. Schedule it once a day if the host offers scheduled jobs.

## Privacy
Riders see the driver's changes and the driver sees the riders'. Riders do not
see each other's. **What changed** only names people the member may still see.

Notifications about these changes are items 7.1, 7.2 and 7.6 and are not built.

Tests: `carpools/tests/test_reshuffle.py`.
