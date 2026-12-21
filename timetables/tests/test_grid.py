from datetime import time

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from timetables.models import ClassBlock
from timetables.services import week_grid

URL = "timetables:timetable"


def block(weekday, start, end, code="C1"):
    """An unsaved class: week_grid needs no database."""
    return ClassBlock(
        course_code=code, weekday=weekday, start_time=time(*start), end_time=time(*end)
    )


def test_no_classes_gives_no_grid():
    assert week_grid([]) is None


def test_weekdays_only_when_no_weekend_classes():
    grid = week_grid([block(0, (9, 0), (10, 0))])
    assert [name for _, name in grid.days] == [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
    ]


def test_weekend_column_added_only_for_used_day():
    grid = week_grid([block(0, (9, 0), (10, 0)), block(6, (9, 0), (10, 0))])
    assert [d for d, _ in grid.days] == [0, 1, 2, 3, 4, 6]
    sunday = [c for c in grid.classes if c.block.weekday == 6][0]
    assert sunday.column == 7


def test_hours_span_earliest_to_latest_class():
    grid = week_grid([block(1, (8, 10), (9, 30)), block(3, (17, 10), (18, 30))])
    assert [h for h, _ in grid.hours] == [time(h) for h in range(8, 19)]
    assert grid.rows == 11 * grid.rows_per_hour
    assert grid.hours[0][1] == 2  # row 1 holds the day headers


def test_class_position_and_span():
    grid = week_grid([block(2, (9, 40), (11, 0))])
    (item,) = grid.classes
    assert item.column == 4  # Wednesday, after the hour column
    assert item.row == 2 + 40 // 10  # 40 minutes after the 09:00 grid start
    assert item.span == 80 // 10


def test_uneven_minutes_round_outwards():
    grid = week_grid([block(0, (9, 5), (9, 52))])
    (item,) = grid.classes
    assert item.row == 2  # 09:05 rounds down to 09:00
    assert item.span == 6  # 09:52 rounds up to 10:00


@pytest.mark.django_db
def test_page_shows_grid_with_own_classes_only(client):
    org = make_org()
    me, other = make_member(org, "me"), make_member(org, "other")
    for member, code in ((me, "MINE101"), (other, "THEIRS9")):
        ClassBlock.objects.create(
            profile=member,
            course_code=code,
            weekday=0,
            start_time=time(9),
            end_time=time(10),
            campus=member.campus,
        )
    client.force_login(me.user)
    html = client.get(reverse(URL)).content.decode()
    grid_html = html[html.index('data-testid="timetable-grid"') :]
    assert "MINE101" in grid_html
    assert "THEIRS9" not in html
    mine = ClassBlock.objects.get(course_code="MINE101")
    assert f'href="{reverse("timetables:edit", args=[mine.pk])}"' in grid_html


@pytest.mark.django_db
def test_no_grid_without_classes(client):
    member = make_member(make_org())
    client.force_login(member.user)
    assert b'data-testid="timetable-grid"' not in client.get(reverse(URL)).content
