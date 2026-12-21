# My timetable page

Roadmap: 4.2

## What it does
`/timetable/` (`timetables:timetable`, member login required) lists the member's
own classes as a weekly grid (see `weekly_timetable_grid.md`, 4.5) and grouped by weekday, with an empty state when there are none. The header
shows **My timetable** for members.

## Files
| File | Role |
|---|---|
| `timetables/views.py` | `timetable` view and `group_by_weekday()` helper |
| `timetables/urls.py` | routes, namespace `timetables` |
| `timetables/templates/timetables/timetable.html` | page |

## Privacy
The queryset is always `ClassBlock.objects.filter(profile=request.member)`.

## Tests
`timetables/tests/test_views.py`.
