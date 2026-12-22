"""Timetable calculations used by the timetable page and by matching."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import time

from timetables.models import ClassBlock

WEEKDAY_NAMES = dict(ClassBlock.WEEKDAYS)


@dataclass(frozen=True)
class CommuteDay:
    weekday: int
    arrive: time  # start of the first class
    leave: time  # end of the last class

    @property
    def name(self) -> str:
        return WEEKDAY_NAMES[self.weekday]


def commute_days(blocks: Iterable[ClassBlock]) -> dict[int, CommuteDay]:
    """Arrival and departure per weekday from a member's classes (days without classes omitted)."""
    days: dict[int, CommuteDay] = {}
    for b in blocks:
        current = days.get(b.weekday)
        if current is None:
            days[b.weekday] = CommuteDay(b.weekday, b.start_time, b.end_time)
        else:
            days[b.weekday] = CommuteDay(
                b.weekday, min(current.arrive, b.start_time), max(current.leave, b.end_time)
            )
    return dict(sorted(days.items()))


def commute_times(profile) -> dict[int, CommuteDay]:
    """Commute days for one member, read from the database."""
    return commute_days(ClassBlock.objects.filter(profile=profile))


# Weekly grid ---------------------------------------------------------------

SLOT_MINUTES = 10  # one grid row; demo classes start at :10 and :40
WEEKEND = (5, 6)


@dataclass(frozen=True)
class GridClass:
    block: ClassBlock
    column: int  # CSS grid column (1 is the hour labels)
    row: int  # CSS grid row where the class starts (1 is the day headers)
    span: int  # number of rows the class covers


@dataclass(frozen=True)
class WeekGrid:
    days: list[tuple[int, str]]  # (weekday, name) per column, Monday first
    hours: list[tuple[time, int]]  # (hour, CSS grid row) for each hour label
    classes: list[GridClass]
    rows: int  # number of time rows below the header

    @property
    def rows_per_hour(self) -> int:
        return 60 // SLOT_MINUTES


def _minutes(t: time) -> int:
    return t.hour * 60 + t.minute


def week_grid(blocks: Iterable[ClassBlock]) -> WeekGrid | None:
    """Lay a member's classes out on a Monday-to-Friday grid (no queries).

    Weekend columns are added only when a class falls on that day. The grid
    runs from the hour of the earliest class to the hour after the latest one.
    Returns None when there are no classes.
    """
    blocks = list(blocks)
    if not blocks:
        return None
    weekdays = list(range(5)) + [d for d in WEEKEND if any(b.weekday == d for b in blocks)]
    columns = {d: i + 2 for i, d in enumerate(weekdays)}
    first_hour = min(_minutes(b.start_time) for b in blocks) // 60
    last_hour = -(-max(_minutes(b.end_time) for b in blocks) // 60)  # round up
    grid_start = first_hour * 60
    per_hour = 60 // SLOT_MINUTES
    classes = []
    for b in sorted(blocks, key=lambda b: (b.weekday, b.start_time)):
        start = (_minutes(b.start_time) - grid_start) // SLOT_MINUTES
        end = -(-(_minutes(b.end_time) - grid_start) // SLOT_MINUTES)
        classes.append(GridClass(b, columns[b.weekday], start + 2, max(end - start, 1)))
    return WeekGrid(
        days=[(d, WEEKDAY_NAMES[d]) for d in weekdays],
        hours=[(time(h), (h - first_hour) * per_hour + 2) for h in range(first_hour, last_hour)],
        classes=classes,
        rows=(last_hour - first_hour) * per_hour,
    )


# Copy a day ----------------------------------------------------------------


@dataclass(frozen=True)
class CopyResult:
    created: list[ClassBlock]
    skipped: list[tuple[ClassBlock, int]]  # (source class, target weekday) that would overlap


def copy_day(profile, from_weekday: int, to_weekdays: Iterable[int]) -> CopyResult:
    """Copy one member's classes from one weekday onto other weekdays.

    Course, times and campus are kept. A copy that would overlap a class
    already on the target day is skipped rather than saved, so running the
    same copy twice changes nothing.
    """
    sources = list(ClassBlock.objects.filter(profile=profile, weekday=from_weekday))
    created: list[ClassBlock] = []
    skipped: list[tuple[ClassBlock, int]] = []
    for weekday in sorted(set(to_weekdays) - {from_weekday}):
        for source in sources:
            copy = ClassBlock(
                profile=profile,
                course_code=source.course_code,
                weekday=weekday,
                start_time=source.start_time,
                end_time=source.end_time,
                campus_id=source.campus_id,
            )
            if copy.overlapping().exists():
                skipped.append((source, weekday))
                continue
            copy.save()
            created.append(copy)
    return CopyResult(created, skipped)
