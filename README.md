# Commutiny

**AI-matched rides that turn commuters into community.**

Commutiny is a carpool and networking platform for Canadian universities and
organizations. Students, faculty and staff join with their organization email,
add their class timetable or work schedule and home postal code, and get matched
with people at the same organization who live nearby and travel at the same
times. When a timetable changes, matches are recalculated automatically.

Every shared ride is also a chance to meet someone new. Commutiny matches people
by shared programs, departments and interests as well as by route, so a daily
commute can turn into a study partner, a mentor or a new friend. Planned AI
features will learn from ride history and feedback to suggest the best matches,
book rides from a plain-language chat message, and warn riders early when a
ride may fall through.

Built for any organization: Ontario Tech, University of Toronto, Waterloo, York,
McGill, UBC and more. Each organization's data stays private to its members.

## Where the name comes from

**Commutiny** = **commute** + **community**.

A *commute* is the trip people make every day to campus or work. A *community*
is a group of people who know and help each other. Commutiny is the community
that forms on the commute: people who ride together, get to know each other and
build their network along the way.

The project was first called CarpoolCampus.

## Status

**Version 1.0.** Everything in Phases 1–8 is done, plus interests, icebreakers
and post-ride feedback from Phase 9. In-app notifications and the AI features
are planned next. See [docs/ROADMAP.md](docs/ROADMAP.md) and
[CHANGELOG.md](CHANGELOG.md).

## Features

- **Join with your organization email.** The email domain places you in your
  university or workplace; email confirmation, password reset and account
  deletion are built in.
- **Timetable.** Add classes by hand, copy a day or import a CSV; see your
  week as a calendar and your daily commute times.
- **Matching.** Ranked matches by shared commute days, distance and common
  interests, with filters, preferences, a "You both like…" icebreaker and a
  score breakdown for every match.
- **Live map.** OpenStreetMap maps of your campus and rough home areas, drawn
  as wide circles so no address is ever shown.
- **Carpools.** Send, accept or decline requests; seats, leaving, contact
  details after acceptance, and ratings with quick tags and private feedback.
- **Auto-reshuffle.** When a timetable changes, matches refresh, carpools that
  no longer fit are flagged, and "What changed" explains the difference. A
  `reshuffle` command can run nightly.
- **Safety.** Report and block members; organization admins review reports and
  private feedback.
- **Organization admins.** Dashboard, member list, campuses, members-per-campus
  chart and opt-in matching with nearby organizations.
- **REST API.** Personal access keys for timetable and matches, with a
  documentation page.
- **Design.** A modern Ontario Tech inspired navy and blue design, a phone tab
  bar, keyboard and screen-reader friendly pages.

## What it looks like

- **Home:** a navy hero with a "Find your ride" email box, live organization
  and campus counts and an illustrated matched commute.
- **Matches:** score rings, shared-day chips and icebreakers beside a sticky map.
- **Carpools:** one card per group with a seat meter, contact chips and a map.
- **Timetable:** a navy commute summary and a blue week calendar.

## Demo logins

After `python manage.py seed` (development only):

| Who | Email | Password |
|---|---|---|
| Member and organization admin (Ontario Tech) | `demo.student1@ontariotechu.net` | `carpool-demo` |
| Member and organization admin (University of Toronto) | `demo.student1@mail.utoronto.ca` | `carpool-demo` |
| Any demo member | `demo.student<N>@<domain>` | `carpool-demo` |
| Site admin (`/admin`) | `admin` | `carpool-admin-demo` |

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py seed              # demo data (development only)
python manage.py runserver
```

Open http://127.0.0.1:8000. Admin panel: http://127.0.0.1:8000/admin
(demo login `admin` / `carpool-admin-demo`, created by `seed`).

## Running the checks

```bash
ruff check . && ruff format --check .
python manage.py check
pytest --cov
bandit -q -c pyproject.toml -r . -ll
```

## Documentation

| For | Where |
|---|---|
| Developers | [docs/developer/](docs/developer/architecture.md) |
| Deploying | [docs/developer/deployment.md](docs/developer/deployment.md) |
| Users | [docs/user-manual/](docs/user-manual/index.md) |
| Plan | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Tech stack

Django · Django REST Framework · pytest · SQLite (development) · Tailwind CSS

## License

MIT — see [LICENSE](LICENSE).
