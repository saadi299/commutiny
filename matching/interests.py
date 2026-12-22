"""Common ground between two members: shared hobbies and program.

Adds a small bonus to the match score and gives an icebreaker line such as
"You both like chess and hiking".
"""

from __future__ import annotations

from accounts.models import MemberProfile

POINTS_PER_HOBBY = 3
MAX_HOBBY_POINTS = 9
SAME_PROGRAM_POINTS = 3
SAME_DEPARTMENT_POINTS = 2


def _same(a: str, b: str) -> bool:
    return bool(a) and a.casefold() == b.casefold()


def shared_hobbies(a: MemberProfile, b: MemberProfile) -> list[str]:
    """Hobbies both members listed, in the first member's order and spelling."""
    theirs = {h.casefold() for h in b.hobby_list}
    return [h for h in a.hobby_list if h.casefold() in theirs]


def interest_points(a: MemberProfile, b: MemberProfile) -> int:
    points = min(len(shared_hobbies(a, b)) * POINTS_PER_HOBBY, MAX_HOBBY_POINTS)
    if _same(a.program, b.program):
        points += SAME_PROGRAM_POINTS
    elif _same(a.department, b.department):
        points += SAME_DEPARTMENT_POINTS
    return points


def _join(items: list[str]) -> str:
    items = [i.lower() if i[1:].islower() else i for i in items]
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def icebreaker(a: MemberProfile, b: MemberProfile) -> str:
    """One friendly line about what two members have in common, or ""."""
    hobbies = shared_hobbies(a, b)
    if hobbies:
        line = f"You both like {_join(hobbies[:3])}"
        if _same(a.program, b.program):
            line += f" and study {a.program}"
        return line + "."
    if _same(a.program, b.program):
        return f"You both study {a.program}."
    if _same(a.department, b.department):
        return f"You are both in {a.department}."
    return ""
