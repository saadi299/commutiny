from datetime import time

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from timetables.models import ClassBlock
from timetables.services import copy_day


def add(member, weekday, start, end, code="MATH101"):
    return ClassBlock.objects.create(
        profile=member,
        course_code=code,
        weekday=weekday,
        start_time=time(*start),
        end_time=time(*end),
        campus=member.campus,
    )


def days_of(member):
    return sorted(
        ClassBlock.objects.filter(profile=member).values_list(
            "weekday", "course_code", "start_time"
        )
    )


@pytest.mark.django_db
def test_copy_day_copies_every_class_onto_each_target():
    member = make_member(make_org())
    add(member, 0, (9, 0), (10, 0), "MATH101")
    add(member, 0, (11, 0), (12, 30), "PHYS102")
    result = copy_day(member, 0, [2, 4])
    assert len(result.created) == 4 and result.skipped == []
    assert days_of(member) == [
        (0, "MATH101", time(9)),
        (0, "PHYS102", time(11)),
        (2, "MATH101", time(9)),
        (2, "PHYS102", time(11)),
        (4, "MATH101", time(9)),
        (4, "PHYS102", time(11)),
    ]
    copied = ClassBlock.objects.get(profile=member, weekday=2, course_code="PHYS102")
    assert (copied.end_time, copied.campus_id) == (time(12, 30), member.campus_id)


@pytest.mark.django_db
def test_copy_day_skips_overlaps_and_is_safe_to_repeat():
    member = make_member(make_org())
    add(member, 0, (9, 0), (10, 0), "MATH101")
    add(member, 0, (13, 0), (14, 0), "CHEM110")
    add(member, 1, (9, 30), (10, 30), "BIO120")
    result = copy_day(member, 0, [1])
    assert [b.course_code for b in result.created] == ["CHEM110"]
    assert [(b.course_code, d) for b, d in result.skipped] == [("MATH101", 1)]
    again = copy_day(member, 0, [1])
    assert again.created == [] and len(again.skipped) == 2
    assert ClassBlock.objects.filter(profile=member, weekday=1).count() == 2


@pytest.mark.django_db
def test_copy_day_ignores_source_day_and_other_members():
    org = make_org()
    member, other = make_member(org, "me"), make_member(org, "other")
    add(member, 0, (9, 0), (10, 0))
    add(other, 0, (15, 0), (16, 0), "OTHER1")
    result = copy_day(member, 0, [0, 3])
    assert len(result.created) == 1
    assert ClassBlock.objects.filter(profile=other).count() == 1
    assert not ClassBlock.objects.filter(profile=member, course_code="OTHER1").exists()


@pytest.mark.django_db
def test_page_offers_only_own_days_and_copies(client):
    org = make_org()
    member, other = make_member(org, "me"), make_member(org, "other")
    add(member, 1, (9, 0), (10, 0))
    add(other, 4, (9, 0), (10, 0))
    client.force_login(member.user)
    url = reverse("timetables:copy_day")
    page = client.get(url)
    assert page.status_code == 200
    assert page.context["form"].fields["from_weekday"].choices == [(1, "Tuesday")]
    response = client.post(url, {"from_weekday": 1, "to_weekdays": [3]}, follow=True)
    assert response.redirect_chain[-1][0] == reverse("timetables:timetable")
    assert b"Copied 1 class(es)." in response.content
    assert ClassBlock.objects.filter(profile=member, weekday=3).exists()


@pytest.mark.django_db
def test_page_reports_skipped_classes(client):
    member = make_member(make_org())
    add(member, 0, (9, 0), (10, 0), "MATH101")
    add(member, 2, (9, 0), (10, 0), "ENG200")
    client.force_login(member.user)
    response = client.post(
        reverse("timetables:copy_day"), {"from_weekday": 0, "to_weekdays": [2]}, follow=True
    )
    assert b"Skipped MATH101 on Wednesday" in response.content
    assert ClassBlock.objects.filter(profile=member, weekday=2).count() == 1


@pytest.mark.django_db
def test_page_rejects_bad_choices(client):
    member = make_member(make_org())
    add(member, 0, (9, 0), (10, 0))
    client.force_login(member.user)
    url = reverse("timetables:copy_day")
    same_day = client.post(url, {"from_weekday": 0, "to_weekdays": [0]})
    assert "Choose at least one other day." in same_day.context["form"].errors["to_weekdays"]
    empty_day = client.post(url, {"from_weekday": 4, "to_weekdays": [1]})
    assert "from_weekday" in empty_day.context["form"].errors
    assert ClassBlock.objects.filter(profile=member).count() == 1


@pytest.mark.django_db
def test_page_without_classes_redirects(client):
    member = make_member(make_org())
    client.force_login(member.user)
    response = client.get(reverse("timetables:copy_day"))
    assert response.status_code == 302
    assert response.url == reverse("timetables:timetable")


@pytest.mark.django_db
def test_timetable_shows_copy_link_only_with_classes(client):
    member = make_member(make_org())
    client.force_login(member.user)
    url = reverse("timetables:timetable")
    copy_url = reverse("timetables:copy_day").encode()
    assert copy_url not in client.get(url).content
    add(member, 0, (9, 0), (10, 0))
    assert copy_url in client.get(url).content


def test_copy_page_requires_login(client):
    response = client.get(reverse("timetables:copy_day"))
    assert response.status_code == 302
    assert "login" in response.url
