# Email verification

Roadmap: 3.4

## What it does
After sign-up a confirmation email is sent (printed to the console in
development). The link `/accounts/verify/<token>/` sets `MemberProfile.is_verified`.
Unverified members see a banner with a **Resend email** button
(`POST /accounts/verify/resend/`).

## Design
- Tokens use `django.core.signing` with salt `accounts.verify-email` and
  `max_age` of 3 days, so no table is needed. The token holds the profile id and
  the email; changing the email invalidates old links.
- Invalid, tampered and expired links show an error and change nothing.
- A correctly signed link is also refused when its profile has been deleted or
  the member's email no longer matches the one in the token.

## Files
`accounts/verification.py`, `accounts/views.py`, `accounts/urls.py`, `templates/base.html`.

## Tests
`accounts/tests/test_verification.py`, including links refused after an email
change or a deleted profile.
