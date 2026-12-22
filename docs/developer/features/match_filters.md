# Filter matches

Roadmap: 5.8

`/matches/?day=0&max_km=10&role=driver` narrows the Matches page.
`MatchFilterForm` (`matching/forms.py`) reads the address; values that make no
sense are ignored. `ranked_matches()` applies the filters before its limit of 20.

- **day**: the weekday must be one you share.
- **max_km**: hides members whose distance is unknown.
- **role**: "Can drive" and "Can ride" both include members who do either.

Tests: `matching/tests/test_filters_and_preferences.py`.
