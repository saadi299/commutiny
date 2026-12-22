"""Reading a timetable from a CSV file (as saved by Excel or Google Sheets)."""

import csv
import io
from datetime import datetime, time

from django.core.exceptions import ValidationError
from django.db import transaction

from organizations.models import Campus
from timetables.models import ClassBlock

REQUIRED = ("course", "day", "start", "end")
MAX_BYTES = 100_000
MAX_ROWS = 100
TIME_FORMATS = ("%H:%M", "%H:%M:%S", "%I:%M %p", "%I:%M%p")
DAYS = {name.lower(): number for number, name in ClassBlock.WEEKDAYS}
DAYS |= {name[:3]: number for name, number in list(DAYS.items())}


class ImportProblem(Exception):
    """The file was not imported. `problems` says why, one line each."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("; ".join(problems))


def _parse_time(text: str) -> time:
    for fmt in TIME_FORMATS:
        try:
            return datetime.strptime(text.strip().upper(), fmt).time()
        except ValueError:
            continue
    raise ValueError(f'"{text}" is not a time such as 09:40')


def _read_rows(data: bytes) -> list[dict]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ImportProblem(["This is not a CSV file. Save your sheet as CSV first."]) from exc
    try:
        reader = csv.DictReader(io.StringIO(text), skipinitialspace=True)
        reader.fieldnames = [(name or "").strip().lower() for name in reader.fieldnames or []]
        missing = [name for name in REQUIRED if name not in reader.fieldnames]
        if missing:
            raise ImportProblem([f"The first line must name these columns: {', '.join(missing)}."])
        rows = [row for row in reader if any(v for v in row.values() if isinstance(v, str))]
    except csv.Error as exc:
        raise ImportProblem(["This is not a CSV file. Save your sheet as CSV first."]) from exc
    if not rows:
        raise ImportProblem(["The file has no classes."])
    if len(rows) > MAX_ROWS:
        raise ImportProblem([f"The file has more than {MAX_ROWS} classes."])
    return rows


@transaction.atomic
def import_timetable(profile, data: bytes) -> tuple[int, int]:
    """Add every class in the file: (added, already there). All or nothing.

    Raises ImportProblem listing every bad row; then no class is added.
    """
    campuses = {c.name.lower(): c for c in Campus.objects.filter(organization=profile.organization)}
    added = existing = 0
    problems = []
    for number, row in enumerate(_read_rows(data), start=1):
        values = {k: v.strip() for k, v in row.items() if k and isinstance(v, str)}
        try:
            day = DAYS.get(values.get("day", "").lower())
            if day is None:
                raise ValueError(f'"{values.get("day", "")}" is not a day of the week')
            if not values.get("course"):
                raise ValueError("the course is missing")
            campus = profile.campus
            if values.get("campus"):
                campus = campuses.get(values["campus"].lower())
            if campus is None:
                raise ValueError("choose a campus of your own organization")
            block = ClassBlock(
                profile=profile,
                course_code=" ".join(values["course"].split()).upper(),
                weekday=day,
                start_time=_parse_time(values.get("start", "")),
                end_time=_parse_time(values.get("end", "")),
                campus=campus,
            )
            same = {
                f: getattr(block, f) for f in ("course_code", "weekday", "start_time", "end_time")
            }
            if ClassBlock.objects.filter(profile=profile, campus=campus, **same).exists():
                existing += 1
                continue
            block.full_clean()
            block.save()
            added += 1
        except ValidationError as exc:
            problems.append(f"Class {number}: {' '.join(exc.messages)}")
        except ValueError as exc:
            problems.append(f"Class {number}: {exc}.")
    if problems:
        raise ImportProblem(problems)
    return added, existing
