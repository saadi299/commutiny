# Deployment

Commutiny is one Django app: one web service and one Postgres database. It
runs on any host that builds a Python app from the repository, such as Render
or Railway.

## Free hosting: Render, Neon and Brevo

`render.yaml` in the repository root sets everything up except the accounts.

| Part | Service | Free limits (checked 2026-12-22) |
|---|---|---|
| Web app | [Render](https://render.com/docs/free) | 750 hours a month; sleeps after 15 minutes without visitors, then takes about a minute to wake |
| Database | [Neon](https://neon.com/docs/introduction/plans) | 1 GB, 100 compute hours a month, no expiry listed |
| Email | [Brevo](https://www.brevo.com/features/email-api/) | 300 emails a day |

Do not use Render's free Postgres: it expires 30 days after creation.

1. **Neon:** create a project named `commutiny` in an AWS US East (Ohio) region.
   Click **Connect**, turn **Connection pooling** off and copy the connection string.
2. **Brevo:** verify a sender address, then create an SMTP key under
   **SMTP & API**. Keep the SMTP login and the key.
3. **Render:** sign in with GitHub, choose **New > Blueprint**, connect this
   repository and fill in the values it asks for:

| Render asks for | Value |
|---|---|
| `DATABASE_URL` | the Neon connection string |
| `DJANGO_EMAIL_HOST_USER` | the Brevo SMTP login |
| `DJANGO_EMAIL_HOST_PASSWORD` | the Brevo SMTP key |
| `DJANGO_DEFAULT_FROM_EMAIL` | the sender address verified in Brevo |
| `DJANGO_SUPPORT_EMAIL` | an address someone reads; it is shown on every page |

Render generates the secret key and the admin password. To sign in at
`/admin/`, use `admin` and the value of `ADMIN_PASSWORD` from the service's
**Environment** page. Changing that value later does not change the password;
change it inside `/admin/`.

Notes:

- Email uses port 2525 because free Render services block 25, 465 and 587.
- Without a domain of your own, Brevo may replace a Gmail sender address with
  one of its own, and messages are more likely to land in spam.
- Render deploys `main` after its GitHub checks pass.

## Any other host: build and start

| Step | Command |
|---|---|
| Build | `pip install -r requirements.txt && python manage.py collectstatic --noinput` |
| Start | `python manage.py migrate --noinput && python manage.py load_organizations && python manage.py ensure_admin && gunicorn config.wsgi` |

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
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | the first admin account, created by `ensure_admin` |
| `DJANGO_EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
| `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD` | from your transactional email service |
| `DJANGO_DEFAULT_FROM_EMAIL` | the address emails come from |
| `DJANGO_SUPPORT_EMAIL` | an address someone reads |
| `DJANGO_SECURE_HSTS_PRELOAD` | optional; `true` only on a custom domain you will submit to [hstspreload.org](https://hstspreload.org/). Leave it unset on `onrender.com` |

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## After the first deploy

1. Sign in at `/admin/` with the admin account.
2. Smoke test: sign up with an organization email, confirm it from the email,
   add two classes, set a home postal code and open My matches.
3. Add the live link to the repository's About box and the README.
