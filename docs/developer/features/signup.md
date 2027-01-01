# Sign up with an organization email

Roadmap: 3.2

## What it does
`/accounts/signup/` (`accounts:signup`) creates a `User` (username = lower-case
email) and a `MemberProfile` in the organization found by
`organizations.services.organization_for_email`. The new member is logged in and
placed on their organization's first campus (they can change it later).

## Files
| File | Role |
|---|---|
| `accounts/forms.py` | `SignUpForm`: domain lookup, duplicate check, Django password validators |
| `accounts/views.py` | `signup` view (atomic user + profile creation) |
| `accounts/templates/accounts/signup.html`, `_field.html` | form templates |
| `templates/base.html` | "Sign up" button for visitors |

## Rules
- Unsupported domains get an error linking to the supported organizations page.
- Duplicate emails are rejected case-insensitively.
- Passwords go through `AUTH_PASSWORD_VALIDATORS`.
- A member who is already signed in is sent to the home page instead of the
  form, so one login cannot create a second account.

## Tests
`accounts/tests/test_signup.py`, including the redirect for signed-in members.
