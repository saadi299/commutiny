# Seats and capacity

Roadmap: 6.7

`Carpool.seats` (1 to 7, default 3) counts riders, not the driver.
`accept_request()` raises `CannotAccept` when the carpool is full, and the
request stays pending. It locks the carpool row first, so two accepts at the
same moment cannot share the last seat. `set_seats()` refuses a number below the
current riders.

Tests: `carpools/tests/test_manage.py`.
