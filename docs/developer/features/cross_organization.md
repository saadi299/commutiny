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

Demo: TMU and UofT St. George take part.
Tests: `matching/tests/test_cross_organization.py`.
