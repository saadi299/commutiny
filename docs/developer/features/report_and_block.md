# Report and block

Roadmap: 8.8, 8.9

`safety.services.known_to(member)` lists who can be reported or blocked:
current matches and anyone they ever had a request with.

- **Report**: stored with a reason and details for the organization's admins,
  who see the reporter's name. The reported member is not told.
- **Block**: works both ways. `candidates_for()` leaves out both people, waiting
  requests are cancelled and a ride between the two ends. Unblock at
  `/safety/blocked/`.

Tests: `safety/tests/test_safety.py`.
