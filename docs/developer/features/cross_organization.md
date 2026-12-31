# Matching across organizations

Roadmap: 8.15

Two members of different organizations are candidates only when all of these hold:

1. Both organizations have `Organization.allow_cross_org` (switched by an
   organization admin on the dashboard).
2. Both members ticked `MemberProfile.cross_org` on **Edit profile**.
3. Their campuses are at most 5 km apart (`NEARBY_CAMPUS_KM`).

Both are off by default. `candidates_for()` is the only place that applies the
rule, and it gives the same answer from both sides. Matches from elsewhere show
their organization's name. Reports go to the reported member's organization.

Cached matches stay correct across organizations: when a member who opted in
changes a class, `matching/signals.py` clears the cache of every member who
opted in, wherever they study. A class change by a member who did not opt in
clears only their own campus.

Demo: TMU and UofT St. George take part.
Tests: `matching/tests/test_cross_organization.py`, including the cache being
cleared by an opted-in member's class change at another organization and kept
for an ordinary member's.
