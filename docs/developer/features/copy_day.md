# Copy a day's classes

Roadmap: 4.9

## What it does
**My timetable** shows a **Copy a day** button once the member has a class.
`/timetable/copy-day/` (`timetables:copy_day`) asks for one day that has classes
and one or more days to copy them onto. Each class is copied with the same
course code, times and campus. The member returns to **My timetable** with a
"Copied N class(es)." message and one warning per class that was skipped.
With no classes yet, the page redirects back to **My timetable**.

## How it works
`timetables.services.copy_day(profile, from_weekday, to_weekdays)` returns a
`CopyResult`:

| Field | Meaning |
|---|---|
| `created` | the new `ClassBlock` rows |
| `skipped` | `(source_class, weekday)` pairs that would overlap |

The source day is ignored if it is also a target. Each copy is checked with
`ClassBlock.overlapping()` before it is saved, so a copy that clashes with an
existing class (or with one copied a moment earlier) is skipped instead of
raising. Running the same copy twice therefore adds nothing the second time.

`CopyDayForm` offers only weekdays where the member already has classes, and
rejects a target list that contains only the source day. Warning messages now
use an amber style in `templates/base.html`.

## Privacy
The form's day list and the service both filter
`ClassBlock.objects.filter(profile=...)` with the logged-in member, so another
member's classes are never read or copied.

## Tests
`timetables/tests/test_copy_day.py`.
