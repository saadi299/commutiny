# Commutiny

**AI-matched rides that turn commuters into community.**

Commutiny is a carpool and networking platform for Canadian universities and
organizations. Students, faculty and staff join with their organization email,
add their class timetable or work schedule and home postal code, and get matched
with people at the same organization who live nearby and travel at the same
times. When a timetable changes, matches are recalculated automatically.

Every shared ride is also a chance to meet someone new. Commutiny matches people
by shared programs, departments and interests as well as by route, so a daily
commute can turn into a study partner, a mentor or a new friend. AI features
learn from ride history and feedback to suggest the best matches, book rides
from a plain-language chat message, and warn riders early when a ride may fall
through.

Built for any organization: Ontario Tech, University of Toronto, Waterloo, York,
McGill, UBC and more. Each organization's data stays private to its members.

## Where the name comes from

**Commutiny** = **commute** + **community**.

A *commute* is the trip people make every day to campus or work. A *community*
is a group of people who know and help each other. Commutiny is the community
that forms on the commute: people who ride together, get to know each other and
build their network along the way.

The project was first called CarpoolCampus. The code, URLs and repository name
still use that name until the rename is finished (see ROADMAP item 9.1).

## Status

Early development. See [docs/ROADMAP.md](docs/ROADMAP.md) for what is done and
what is coming next, and [CHANGELOG.md](CHANGELOG.md) for recent changes.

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
| Users | [docs/user-manual/](docs/user-manual/getting-started.md) |
| Plan | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Tech stack

Django · Django REST Framework · pytest · SQLite (development) · Tailwind CSS

## License

MIT — see [LICENSE](LICENSE).
