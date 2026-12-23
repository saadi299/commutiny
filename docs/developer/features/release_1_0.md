# Version 1.0

Roadmap: 8.17

## What it does

- `core/version.py` holds `__version__ = "1.0.0"`.
- `core.context_processors.site` exposes it as `VERSION`; the footer shows
  "Version 1.0.0" (`data-testid="version"`).
- `docs/user-manual/index.md` links every user guide, grouped by topic. A test
  fails if a new guide in `docs/user-manual/features/` is not linked there.
- The README lists the features, what the main screens look like and the demo
  logins.

## Releasing a new version

1. Change `__version__` in `core/version.py` (semantic versioning).
2. Add a line to `CHANGELOG.md`.
3. Merge to `main`.

## Tests

`core/tests/test_version.py`.
