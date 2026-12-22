"""Program, department and hobbies: what members can bond over on the ride."""

from __future__ import annotations

import re

MAX_HOBBIES = 8
MAX_HOBBY_LENGTH = 30


def hobby_list(text: str) -> list[str]:
    """Comma-separated hobbies as a clean list: trimmed, no duplicates, in order."""
    seen: set[str] = set()
    hobbies = []
    for raw in (text or "").split(","):
        hobby = re.sub(r"\s+", " ", raw).strip()
        key = hobby.casefold()
        if hobby and key not in seen:
            seen.add(key)
            hobbies.append(hobby[:1].upper() + hobby[1:])
    return hobbies


def normalize_hobbies(text: str) -> str:
    """The stored form of hobbies: "Hiking, Chess, K-pop"."""
    return ", ".join(hobby_list(text))
