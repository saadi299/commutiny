# Leave, remove or end a carpool

Roadmap: 6.8

| Address | Who | Effect |
|---|---|---|
| `/carpools/<id>/leave/` | rider | leaves |
| `/carpools/<id>/remove/<member>/` | driver | removes that rider |
| `/carpools/<id>/end/` | driver | deletes the carpool |

GET shows a confirmation page, POST does it. Anyone else gets a 404.

Tests: `carpools/tests/test_manage.py`.
