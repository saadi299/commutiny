# Weekly timetable grid

Roadmap: 4.5

## What it does
**My timetable** (`/timetable/`) shows a **Your week** grid above the day-by-day
list: one column per weekday, one row per 10 minutes, and each class drawn as a
block from its start to its end. Clicking a block opens **Edit class**. Monday to
Friday always show; Saturday and Sunday appear only when they have a class. The
grid runs from the hour of the earliest class to the hour after the latest one.

## How it works
`timetables.services.week_grid(blocks)` lays classes out with no queries and
returns a `WeekGrid` (or `None` with no classes):

| Field | Meaning |
|---|---|
| `days` | `(weekday, name)` per column, Monday first |
| `hours` | `(hour, css_row)` for each hour label |
| `classes` | `GridClass(block, column, row, span)` per class |
| `rows`, `rows_per_hour` | size of the time rows (`SLOT_MINUTES = 10`) |

Positions are CSS grid lines: column 1 holds the hour labels and row 1 the day
headers. Starts round down and ends round up to the 10-minute slot. The template
places each block with inline `grid-column` / `grid-row` styles. On narrow
screens the grid scrolls sideways inside its card (`relative overflow-x-auto`,
so the screen-reader-only day suffixes stay inside it).

## Privacy
The view passes the same `ClassBlock.objects.filter(profile=request.member)`
queryset to the grid, so only the member's own classes are drawn.

## Tests
`timetables/tests/test_grid.py`.
