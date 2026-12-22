# Demo timetables (seed)

Roadmap: 4.7

## What it does
`timetables.demo.seed_demo_timetables` (a `seed` step) gives every demo member
a realistic week of 4–10 classes on weekdays between 08:10 and 20:00, on
their own campus.

## Design
- Each campus gets three cohort patterns (`make_cohort`): a set of days such as
  Monday-Wednesday-Friday, a start slot per day and one or two back-to-back
  classes. Three in four members follow a cohort (weighted 3:2:1), the rest get
  a random week (`random_week`). `demo.student1@…` always follows the first
  cohort, so the demo login has classmates with several shared days.
- Classes use a shared grid of eight 80-minute slots (like real lecture blocks),
  so members on the same campus often share commute times, which makes matching
  interesting, and generated classes can never overlap.
- Course codes follow each organization's `course_code_style` and `subjects` from
  `data/canadian_universities.yaml`, for example `SOFE 3980U`, `CSC209H1`, `EECS 2030`.
- `random.Random(2026)` makes the result the same everywhere; members who already
  have classes are skipped, so the step is safe to run twice.

## Tests
`timetables/tests/test_demo_seed.py`.
