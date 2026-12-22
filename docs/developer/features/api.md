# REST API

Roadmap: 8.10 to 8.13

Version 1 lives under `/api/v1/`; `/api/` documents every address for users.

- **Access**: a key (`Authorization: Token …`, created on `/api/`) or the
  website's login. A new password deletes the key.
- **Permissions**: `IsMember` sets `request.member`; matches also need a
  confirmed email (`IsVerifiedMember`).
- **Timetable**: own classes only, checked with `ClassBlock.clean()`, so the
  rules are the same as on the website.
- **Matches**: reuse `ranked_matches()` and `match_with()`. No email, full
  postal code or course name.
- JSON only, at most 60 requests a minute per member. With several server
  processes each counts separately unless a shared cache is configured.

Tests: `api/tests/test_api.py`.
