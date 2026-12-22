# Import a timetable from CSV

Roadmap: 4.10

`/timetable/import/` passes the file to `timetables.csv_import.import_timetable`.
Columns: `course`, `day`, `start`, `end` and optional `campus` (empty means the
member's own). Days may be shortened to three letters; times may be 24-hour or
AM/PM.

- All or nothing: any bad row raises `ImportProblem` listing every problem.
- Classes already on the timetable are skipped, so importing twice is harmless.
- Limits: 100 KB and 100 classes. Campuses come only from the own organization.

Tests: `timetables/tests/test_import.py`.
