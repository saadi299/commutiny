"""Realistic, fictional weekly timetables for the demo members (seed step).

Classes sit on a shared grid of 80-minute slots, the way universities schedule
lectures. Like real programs, most members follow one of a few cohort patterns
per campus (for example Monday-Wednesday-Friday mornings), so classmates share
commute days the way real students do. Slots never overlap, so every
generated timetable is valid.
"""

import random
from datetime import time
from pathlib import Path

import yaml
from django.conf import settings

from accounts.models import MemberProfile
from timetables.models import ClassBlock

SEED = 2026
# (start, end) pairs, 80 minutes each with a 10-minute gap, 08:10 to 20:00.
SLOTS = [
    (time(8, 10), time(9, 30)),
    (time(9, 40), time(11, 0)),
    (time(11, 10), time(12, 30)),
    (time(12, 40), time(14, 0)),
    (time(14, 10), time(15, 30)),
    (time(15, 40), time(17, 0)),
    (time(17, 10), time(18, 30)),
    (time(18, 40), time(20, 0)),
]


def course_styles() -> dict[str, tuple[str, list[str]]]:
    path = Path(settings.BASE_DIR) / "data" / "canadian_universities.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {o["code"]: (o["course_code_style"], o["subjects"]) for o in data["organizations"]}


def make_course_code(style: str, subjects: list[str], rng: random.Random) -> str:
    digits = 3 if style.endswith("H1") else 4
    number = str(rng.randint(1, 4)) + "".join(str(rng.randint(0, 9)) for _ in range(digits - 1))
    return style.replace("{SUBJ}", rng.choice(subjects)).replace("{NUM}", number)


DAY_PATTERNS = [(0, 2, 4), (1, 3), (0, 1, 2, 3), (0, 2, 3, 4), (1, 2, 3, 4), (0, 1, 3, 4)]
COHORTS_PER_CAMPUS = 3
COHORT_SHARE = 0.75  # most students follow their program's pattern


def make_cohort(rng: random.Random) -> list[tuple[int, int, int]]:
    """(weekday, first slot, number of slots) for each day of one cohort."""
    days = rng.choice(DAY_PATTERNS)
    return [(d, rng.randint(0, 5), rng.randint(1, 2)) for d in days]


def random_week(rng: random.Random) -> list[tuple[int, int, int]]:
    days = sorted(rng.sample(range(5), rng.randint(2, 4)))
    return [(d, rng.randint(0, 6), 1) for d in days]


def slots_for(week: list[tuple[int, int, int]]) -> list[tuple[int, int]]:
    """Expand (day, first, count) into (day, slot) pairs that fit the grid."""
    pairs = []
    for day, first, count in week:
        first = min(first, len(SLOTS) - count)
        pairs += [(day, first + i) for i in range(count)]
    return pairs


def seed_demo_timetables(stdout) -> None:
    """Give each demo member a realistic week (4-10 classes), unless they have classes."""
    rng = random.Random(SEED)  # noqa: S311 - demo data, not security
    styles = course_styles()
    cohorts: dict[int, list[list[tuple[int, int, int]]]] = {}
    members = (
        MemberProfile.objects.filter(
            user__username__startswith="demo.student", campus__isnull=False
        )
        .exclude(classes__isnull=False)
        .select_related("user", "organization", "campus")
        .order_by("pk")
    )
    blocks = []
    for member in members:
        style, subjects = styles.get(member.organization.code, ("{SUBJ} {NUM}", ["GEN"]))
        options = cohorts.setdefault(
            member.campus_id, [make_cohort(rng) for _ in range(COHORTS_PER_CAMPUS)]
        )
        first_member_on_campus = member.user.username.startswith("demo.student1@")
        if first_member_on_campus or rng.random() < COHORT_SHARE:
            week = options[0] if first_member_on_campus else rng.choices(options, (3, 2, 1))[0]
        else:
            week = random_week(rng)
        chosen = slots_for(week)
        while len(chosen) < 4:  # top up short weeks with a free slot
            extra = (rng.randrange(5), rng.randrange(len(SLOTS)))
            if extra not in chosen:
                chosen.append(extra)
        for weekday, slot in sorted(set(chosen)):
            start, end = SLOTS[slot]
            blocks.append(
                ClassBlock(
                    profile=member,
                    course_code=make_course_code(style, subjects, rng),
                    weekday=weekday,
                    start_time=start,
                    end_time=end,
                    campus=member.campus,
                )
            )
    ClassBlock.objects.bulk_create(blocks, batch_size=500)
    stdout.write(f"  {len(blocks)} demo classes created")
