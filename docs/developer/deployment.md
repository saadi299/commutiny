# Deployment

Commutiny is one Django app: one web service and one Postgres database. It
runs on any host that builds a Python app from the repository, such as Render
or Railway.

## Build and start

| Step | Command |
|---|---|
| Build | `pip install -r requirements.txt && python manage.py collectstatic --noinput` |
| Start | `python manage.py migrate --noinput && python manage.py load_organizations && gunicorn config.wsgi` |

`load_organizations` loads the supported universities, their email domains and
campuses. It is safe on every deploy and creates no demo accounts. Never run
`seed` in production; it refuses when `DJANGO_DEBUG` is off.

## Environment variables

| Variable | Value |
|---|---|
| `DJANGO_DEBUG` | `false` |
| `DJANGO_SECRET_KEY` | a new random string of 50+ characters, stored only on the host |
| `DJANGO_ALLOWED_HOSTS` | the app's host name, such as `commutiny.onrender.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | the same host with `https://` in front |
| `DATABASE_URL` | the Postgres connection URL from the host |
| `DJANGO_EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
| `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD` | from your transactional email service |
| `DJANGO_DEFAULT_FROM_EMAIL` | the address emails come from |
| `DJANGO_SUPPORT_EMAIL` | an address someone reads |

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## After the first deploy

1. Open the host's shell and run `python manage.py createsuperuser` with a new,
   strong password.
2. Smoke test: sign up with an organization email, confirm it from the email,
   add two classes, set a home postal code and open My matches.
3. Add the live link to the repository's About box and the README.
