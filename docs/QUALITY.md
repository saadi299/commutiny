# Code quality

Last measured: 2026-12-23

| Measure | Value |
|---|---|
| Tests passing | yes |
| Test coverage | 98.4% |
| Security findings (medium+) | 0 |
| Vulnerable dependencies | 0 |
| Production settings warnings | 1 |
| Lint issues | 0 |

Measured daily with pytest-cov, bandit, pip-audit, `manage.py check --deploy` and ruff.

## History

- 2026-12-23 · Low test coverage in config/settings.py (82%)
