# Code quality

Last measured: 2027-01-01

| Measure | Value |
|---|---|
| Tests passing | yes |
| Test coverage | 99.8% |
| Security findings (medium+) | 0 |
| Vulnerable dependencies | 0 |
| Production settings warnings | 0 |
| Lint issues | 0 |

Measured daily with pytest-cov, bandit, pip-audit, `manage.py check --deploy` and ruff.

## History

- 2027-01-01 · Routine improvement
- 2026-12-31 · Untested guard paths in accounts (verification.py 95%, views.py 99%): a verification link refused after an email change or a deleted profile, and a signed-in member sent home from the signup page, now tested
- 2026-12-30 · Untested guard paths in matching (map.py 96%, signals.py 96%, geo.py 97%): no campus on the map, a blank postal code, and a cross-organization member's class change clearing other organizations' cached matches now tested
- 2026-12-29 · Low test coverage in accounts/demo.py (96%): seeding with no organizations and organizations without a domain or campus now tested
- 2026-12-27 · Model `__str__` labels shown in Django admin were untested (matching/models.py 91%, safety/models.py 93%, carpools/models.py 94%, timetables/models.py 95%): all now covered
- 2026-12-26 · Low test coverage in organizations/loader.py (89%): missing file, mapping-style and blank domains now tested
- 2026-12-25 · About 200 WhiteNoise "No directory at: staticfiles/" warnings in the test run cleared
- 2026-12-24 · HSTS preload deploy warning (security.W021) cleared: preload is now opt-in
- 2026-12-23 · Low test coverage in config/settings.py (82%)
