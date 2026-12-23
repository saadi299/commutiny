"""Post-ride feedback: quick tags and a short comment on top of the star rating.

Positive tags are shown to other members as counts, and only once someone has
enough ratings that nobody can tell who said what. Negative tags and comments
are private: only organization admins see them.
"""

from __future__ import annotations

from collections import Counter, defaultdict

from carpools.models import Rating
from carpools.ratings import MIN_RATINGS_SHOWN

POSITIVE_TAGS = [
    ("on_time", "On time"),
    ("friendly", "Friendly"),
    ("safe_driver", "Safe driving"),
    ("clean_car", "Clean car"),
    ("good_chat", "Great conversation"),
]
NEGATIVE_TAGS = [
    ("late", "Often late"),
    ("no_show", "Did not show up"),
    ("unsafe", "Felt unsafe"),
    ("rude", "Rude or disrespectful"),
]
TAG_LABELS = dict(POSITIVE_TAGS + NEGATIVE_TAGS)
NEGATIVE_KEYS = {key for key, _ in NEGATIVE_TAGS}
MAX_COMMENT = 300


def split_tags(text: str) -> list[str]:
    return [t for t in (text or "").split(",") if t in TAG_LABELS]


def positive_tag_counts(profile_ids) -> dict[int, list[tuple[str, int]]]:
    """{member id: [(label, count), ...]} most common first, for well-rated members only."""
    counts: dict[int, Counter] = defaultdict(Counter)
    totals: Counter = Counter()
    for rated_id, tags in Rating.objects.filter(rated__in=profile_ids).values_list("rated", "tags"):
        totals[rated_id] += 1
        counts[rated_id].update(t for t in split_tags(tags) if t not in NEGATIVE_KEYS)
    return {
        pk: [(TAG_LABELS[key], n) for key, n in counter.most_common()]
        for pk, counter in counts.items()
        if totals[pk] >= MIN_RATINGS_SHOWN and counter
    }


def private_feedback(organization) -> list[Rating]:
    """Ratings in an organization with a negative tag or a comment, newest first (admins)."""
    ratings = (
        Rating.objects.filter(rated__organization=organization)
        .exclude(tags="", comment="")
        .select_related("rater__user", "rated__user")
        .order_by("-updated_at")
    )
    return [r for r in ratings if r.comment or NEGATIVE_KEYS.intersection(split_tags(r.tags))]


def tag_labels(rating: Rating) -> list[tuple[str, bool]]:
    """[(label, is negative), ...] for one rating."""
    return [(TAG_LABELS[t], t in NEGATIVE_KEYS) for t in split_tags(rating.tags)]
