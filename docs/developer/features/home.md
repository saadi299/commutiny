# Home page and project setup

Roadmap: 1.1

## What it does

- Public home page at `/` explaining Commutiny in three steps.
- About page at `/about/` explaining safety, privacy, and how Commutiny works.
- Health check at `/health/` returning `{"status": "ok"}` for CI and hosting.
- `python manage.py seed` command with a demo admin account.

## Landing page

The home page is a landing page in the style of a ride app:

- A full-width navy hero (`{% block hero %}` in `base.html`) with the headline,
  a "Find your ride" email box that opens sign-up with the email filled in
  (`/accounts/signup/?email=...`), and live counts of active organizations and
  campuses. Signed-in members see **See my matches** instead of the form.
- An illustration of a matched commute (pure SVG and HTML, no images).
- "How it works" (`HOW_IT_WORKS`), six feature cards (`FEATURES`), a strip of
  supported organizations (first 12, linking to their detail pages) and a
  closing call to action.

`home` builds its context from `organizations.views.active_organizations()`,
so counts are real and come from two queries.

## Files

| File | Role |
|---|---|
| `config/settings.py` | settings, read from environment variables |
| `core/views.py` | `home`, `about`, and `health` views |
| `core/urls.py` | routes for the core app (namespace `core`) |
| `templates/base.html` | shared layout: header, messages, footer, Tailwind |
| `core/templates/core/home.html` | home page content |
| `core/templates/core/about.html` | about page content |
| `core/management/commands/seed.py` | demo data, ordered `SEED_STEPS` |
| `core/tests/` | tests for home, about, health, and seed |

## Design decisions

- **Tailwind Play CDN** in development keeps setup to `pip install`. Before
  production, replace it with a compiled stylesheet.
- **Seed refuses to run with `DEBUG` off**, so demo accounts cannot reach a live
  site.
- **`SEED_STEPS` list** lets every later feature add its own demo data without
  editing the others.

## Tests

- Home page returns 200, shows the three steps, and includes navigation links.
- About page returns 200 and renders `core/about.html`.
- Health endpoint returns `{"status": "ok"}`.
- Seed creates the admin once and refuses when `DEBUG` is off.
