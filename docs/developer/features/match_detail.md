# Match detail page

Roadmap: 5.9

`/matches/<id>/` (`matching:detail`) shows one candidate: the score split into
shared days (60) and distance (40), and both members' campus times on the days
they share. Members who are not candidates give a 404.

Privacy: first name, role, campus and postal area only. Never an email, a full
postal code or a course name (tested).

Tests: `matching/tests/test_filters_and_preferences.py`.
