# Production readiness

## Overview

Makes the app deployable on a standard Python host. Deploy steps live in
[../deployment.md](../deployment.md).

## Changes

- **Database:** `DATABASES` comes from `DATABASE_URL` through
  `config.env.database_settings`, falling back to SQLite when the variable is
  empty. Connections are reused (`conn_max_age=600`) with health checks.
- **Static files:** WhiteNoise middleware serves collected static files. With
  `DEBUG` off, files are stored compressed (`CompressedStaticFilesStorage`).
  `WHITENOISE_AUTOREFRESH` is pinned to the environment's `DEBUG`: in
  development and tests WhiteNoise reads files straight from the finders, so
  no `collectstatic` is needed; in production it serves `staticfiles/`. Without
  the pin, the test runner's `DEBUG = False` made WhiteNoise warn
  "No directory at: staticfiles/" on every request.
- **Web server:** `gunicorn` runs `config.wsgi`.
- **Proxy HTTPS:** with `DEBUG` off, `SECURE_PROXY_SSL_HEADER` trusts the host's
  `X-Forwarded-Proto` header so the HTTPS redirect does not loop.
- **HSTS preload:** with `DEBUG` off, `SECURE_HSTS_PRELOAD` comes from
  `DJANGO_SECURE_HSTS_PRELOAD` and defaults to off, because preloading commits the
  whole domain to HTTPS for months and shared hosts such as `onrender.com` cannot
  be preloaded. While it is off, the `security.W021` deploy check is listed in
  `SILENCED_SYSTEM_CHECKS`, so `manage.py check --deploy` reports no issues.
- **CSRF:** `CSRF_TRUSTED_ORIGINS` comes from `DJANGO_CSRF_TRUSTED_ORIGINS`.
- **Email:** SMTP settings come from `DJANGO_EMAIL_*` variables, so email
  verification and password reset can send real mail.
- **Organizations in production:** the university loader moved from the `seed`
  command to `organizations/loader.py`. The new `load_organizations` command runs
  it without demo data, with `DEBUG` off.
- **Helpers:** `config/env.py` holds `env_bool`, `env_list` and
  `database_settings`.

## Tests

- `organizations/tests/test_load_organizations.py`: runs with `DEBUG` off, is
  idempotent, creates no accounts.
- `core/tests/test_settings.py`: HSTS preload is off by default with only its
  check silenced, opting in silences nothing, and development silences nothing.
  WhiteNoise autorefresh follows `DEBUG`, and a test request raises no
  missing-`staticfiles/` warning.
- `core/tests/test_env.py`: boolean and list parsing, SQLite fallback and
  Postgres URL parsing.

## Free hosting

- `render.yaml` describes the Render service; see [../deployment.md](../deployment.md).
- `RENDER_EXTERNAL_HOSTNAME`, which Render sets, is added to `ALLOWED_HOSTS` and
  `CSRF_TRUSTED_ORIGINS`.
- `ensure_admin` creates the first admin from `ADMIN_USERNAME` and
  `ADMIN_PASSWORD`, because free Render services have no shell. It never changes
  an existing account. Covered by `core/tests/test_ensure_admin.py`.
