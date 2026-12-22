from datetime import time

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from timetables.models import ClassBlock
from timetables.services import commute_times


def add(member, weekday, start, end):
    ClassBlock.objects.create(
        profile=member,
        course_code="C1",
        weekday=weekday,
        start_time=time(*start),
        end_time=time(*end),
        campus=member.campus,
    )


@pytest.mark.django_db
def test_commute_uses_first_start_and_last_end():
    member = make_member(make_org())
    add(member, 0, (13, 0), (14, 0))
    add(member, 0, (9, 0), (10, 0))
    add(member, 2, (11, 0), (12, 30))
    days = commute_times(member)
    assert list(days) == [0, 2]
    assert (days[0].arrive, days[0].leave) == (time(9), time(14))
    assert days[2].name == "Wednesday"


@pytest.mark.django_db
def test_no_classes_means_no_commute():
    assert commute_times(make_member(make_org())) == {}


@pytest.mark.django_db
def test_summary_on_timetable_page(client):
    member = make_member(make_org())
    add(member, 1, (8, 10), (9, 30))
    client.force_login(member.user)
    html = client.get(reverse("timetables:timetable")).content.decode()
    assert 'data-testid="commute-summary"' in html
    assert "Tuesday</span>" in html
    assert "arrive by 08:10, leave after 09:30" in html
