# Password reset

Roadmap: 3.7

## What it does
- `/accounts/password-reset/` (`accounts:password_reset`): ask for a reset link by
  email. `EmailPasswordResetForm` lower-cases the email; Django matches it
  case-insensitively against active users with a usable password.
- The page always redirects to `/accounts/password-reset/sent/`
  (`accounts:password_reset_done`), whether or not the email has an account, so
  the form cannot be used to find out who is a member.
- The email (printed to the console in development) links to
  `/accounts/password-reset/<uidb64>/<token>/` (`accounts:password_reset_confirm`).
  The member chooses a new password with `StyledSetPasswordForm`, which runs the
  normal password validators, then lands on `/accounts/password-reset/complete/`
  (`accounts:password_reset_complete`).
- The login page links to the reset page ("Forgot your password?").

## Routes and views
All routes are wired in `accounts/urls.py` under `/accounts/password-reset/`:
- `GET /accounts/login/`: includes a styled link to `accounts:password_reset`.
- `GET|POST /accounts/password-reset/` (`accounts:password_reset`): handled by
  `auth_views.PasswordResetView` with `EmailPasswordResetForm`.
- `GET /accounts/password-reset/sent/` (`accounts:password_reset_done`): handled by
  `auth_views.PasswordResetDoneView`.
- `GET|POST /accounts/password-reset/<uidb64>/<token>/` (`accounts:password_reset_confirm`):
  handled by `auth_views.PasswordResetConfirmView` with `StyledSetPasswordForm`.
- `GET /accounts/password-reset/complete/` (`accounts:password_reset_complete`):
  handled by `auth_views.PasswordResetCompleteView`.

## Design and security considerations
- Uses Django's built-in `PasswordResetView` family, so tokens come from
  `default_token_generator`: no table is needed, a link works once (tied to
  the user's password hash and last login timestamp) and expires after
  `PASSWORD_RESET_TIMEOUT` (Django default, 3 days).
- **User enumeration protection**: Submitting an email that does not exist in the
  database still redirects to the identical success page (`accounts:password_reset_done`)
  without sending an email, preventing attackers from probing for registered accounts.
- **Form styling and validation**: `EmailPasswordResetForm` normalizes email casing
  and provides consistent Tailwind form styling. `StyledSetPasswordForm` styles the
  new password inputs and enforces Django's standard password complexity validators.
- **Admin template shadowing**: Templates live in `accounts/templates/accounts/`
  and are named explicitly on each view. Generic `registration/password_reset_*.html`
  names would be shadowed by `django.contrib.admin` templates because the admin app
  is listed earlier in `INSTALLED_APPS`.
- **Email context**: `extra_email_context` explicitly sets `site_name` to
  `settings.SITE_NAME`, since `django.contrib.sites` is not installed.
- **Multi-organization isolation**: No organization data is exposed on any of
  these public unauthenticated views; only the member's authentication credentials
  are modified.

## Files
- `accounts/forms.py`: `EmailPasswordResetForm`, `StyledSetPasswordForm`.
- `accounts/urls.py`: `password_reset`, `password_reset_done`, `password_reset_confirm`, `password_reset_complete`.
- `accounts/templates/accounts/password_reset_form.html`: Request reset form.
- `accounts/templates/accounts/password_reset_done.html`: Confirmation page after submission.
- `accounts/templates/accounts/password_reset_confirm.html`: New password entry form or invalid link notification.
- `accounts/templates/accounts/password_reset_complete.html`: Success notice with login link.
- `accounts/templates/accounts/password_reset_email.txt`: Plaintext reset email template.
- `accounts/templates/accounts/password_reset_subject.txt`: Reset email subject line.
- `accounts/templates/registration/login.html`: Login view containing "Forgot your password?" link.

## Tests
`accounts/tests/test_password_reset.py`:
- `test_login_page_links_to_password_reset`: Verifies the login page contains the link and text.
- `test_reset_request_sends_email_any_case`: Verifies email delivery, subject, greeting, and case insensitivity.
- `test_unknown_email_sends_nothing_but_looks_the_same`: Proves unknown emails redirect identically with no email dispatched.
- `test_full_reset_flow_changes_password`: Walks through requesting reset, following the link, setting a new password, and logging in.
- `test_link_works_only_once`: Confirms the token becomes invalid once consumed.
- `test_tampered_link_is_rejected`: Confirms malformed or invalid tokens are rejected.
- `test_weak_or_mismatched_new_password_is_refused`: Ensures password validators and confirmation checks trigger on weak/mismatched input.

## Demo data
None needed. With `python manage.py seed`, reset any demo student's password and
copy the reset link from the `runserver` console output.
