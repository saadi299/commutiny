# Interests on profiles

Roadmap: 9.2

## What it does

Members can add a **program**, a **department or faculty** and up to eight
**hobbies** on Edit profile. They show on My profile, and later on matches as
an icebreaker (9.3).

## Files

| File | Role |
| --- | --- |
| `accounts/models.py` | `program`, `department`, `hobbies` on `MemberProfile`; `hobby_list` property |
| `accounts/interests.py` | `hobby_list(text)` and `normalize_hobbies(text)`: trim, drop duplicates (case-insensitive), capitalize the first letter |
| `accounts/forms.py` | `ProfileForm` fields and validation: at most `MAX_HOBBIES` (8), each under `MAX_HOBBY_LENGTH` (30) characters |
| `accounts/demo.py` | `seed_demo_interests` seed step: a program, its department and 2–4 hobbies per demo member |
| `accounts/templates/accounts/profile.html` | Interests card (`data-testid="interests"`) |

## Design decisions

- Hobbies are one comma-separated text field, not a tag table: simple to edit,
  easy to compare, and enough for icebreakers.
- Stored normalized (`"Chess, Hiking"`) so comparisons are cheap.
- Saving a profile already clears cached matches for the campus, so interest
  changes reach matching at once.

## Tests

`accounts/tests/test_interests.py`.
