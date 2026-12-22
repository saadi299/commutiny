from datetime import time
from decimal import Decimal

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from matching.models import MatchingPreference
from matching.services import ranked_matches
from timetables.models import ClassBlock

URL = "matching:list"


def add(member, *weekdays, start=time(9), end=time(15)):
    for weekday in weekdays:
        ClassBlock.objects.create(
            profile=member,
            course_code="SECRET 101",
            weekday=weekday,
            start_time=start,
            end_time=end,
            campus=member.campus,
        )


def member_at(org, name, role, lat):
    return make_member(
        org, name, role=role, home_lat=lat and Decimal(lat), home_lng=lat and Decimal("-79.4")
    )


@pytest.fixture
def scene():
    org = make_org()
    me = member_at(org, "me", "both", "43.70")
    near = member_at(org, "near", "driver", "43.71")  # about 1 km
    far = member_at(org, "far", "rider", "43.85")  # about 17 km
    lost = member_at(org, "lost", "both", None)
    add(me, 0, 1)
    add(near, 0)
    add(far, 0, 1)
    add(lost, 1)
    return me, near, far, lost


def names(matches):
    return {m.profile.first_name for m in matches}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "filters,expected",
    [
        ({}, {"Near", "Far", "Lost"}),
        ({"day": 0}, {"Near", "Far"}),  # Monday is 0 and must not count as "no filter"
        ({"day": 1}, {"Far", "Lost"}),
        ({"max_km": 5}, {"Near"}),
        ({"role": "driver"}, {"Near", "Lost"}),
        ({"role": "rider"}, {"Far", "Lost"}),
        ({"day": 1, "role": "driver"}, {"Lost"}),
    ],
)
def test_filters(client, scene, filters, expected):
    me, *_ = scene
    assert names(ranked_matches(me, **filters)) == expected
    client.force_login(me.user)
    html = client.get(reverse(URL), filters).content.decode()
    for name in ("Near", "Far", "Lost"):
        assert (f">{name}</a>" in html) is (name in expected)


@pytest.mark.django_db
def test_nonsense_filters_are_ignored(client, scene):
    client.force_login(scene[0].user)
    response = client.get(reverse(URL), {"day": "x", "max_km": "-1", "role": "pilot"})
    assert response.status_code == 200
    assert len(response.context["matches"]) == 3


@pytest.mark.django_db
def test_filters_that_match_nobody(client, scene):
    client.force_login(scene[0].user)
    html = client.get(reverse(URL), {"day": 6}).content.decode()
    assert 'data-testid="no-filtered-matches"' in html


@pytest.mark.django_db
def test_preferences_page_saves_and_applies(client, scene):
    me, *_ = scene
    client.force_login(me.user)
    assert names(ranked_matches(me)) == {"Near", "Far", "Lost"}
    data = {"max_distance_km": "25", "tolerance_minutes": "30", "min_shared_days": "2"}
    response = client.post(reverse("matching:preferences"), data)
    assert response.status_code == 302
    assert names(ranked_matches(me)) == {"Far"}
    assert MatchingPreference.objects.get().profile == me
    client.post(reverse("matching:preferences"), {**data, "min_shared_days": "0"})
    assert names(ranked_matches(me)) == {"Near", "Far"}  # unknown location hidden by a limit
    assert MatchingPreference.objects.count() == 1


@pytest.mark.django_db
def test_time_tolerance(scene):
    me, *_ = scene
    late = member_at(me.organization, "late", "driver", None)
    add(late, 0, start=time(9, 45), end=time(15, 45))
    assert "Late" not in names(ranked_matches(me))
    MatchingPreference.objects.create(profile=me, tolerance_minutes=45)
    assert "Late" in names(ranked_matches(me))


@pytest.mark.django_db
def test_preferences_reject_other_values_and_need_login(client, scene):
    url = reverse("matching:preferences")
    assert client.get(url).status_code == 302
    client.force_login(scene[0].user)
    client.post(url, {"max_distance_km": "3", "tolerance_minutes": "999", "min_shared_days": "0"})
    assert not MatchingPreference.objects.exists()


@pytest.mark.django_db
def test_detail_page(client, scene):
    me, near, *_ = scene
    client.force_login(me.user)
    html = client.get(reverse("matching:detail", args=[near.pk])).content.decode()
    assert "Near" in html and "09:00–15:00" in html and "Monday" in html
    assert "12 of 60 points" in html
    assert "Ask to carpool" in html
    assert near.user.email not in html and "1A4" not in html and "SECRET" not in html


@pytest.mark.django_db
def test_detail_page_shows_pending_request(client, scene):
    me, near, *_ = scene
    client.force_login(me.user)
    client.post(reverse("carpools:send_request", args=[near.pk]))
    html = client.get(reverse("matching:detail", args=[near.pk])).content.decode()
    assert 'data-testid="pending"' in html and "Ask to carpool" not in html


@pytest.mark.django_db
def test_detail_only_for_candidates(client, scene):
    me, near, *_ = scene
    stranger = make_member(make_org("yorku"), "stranger", role="driver")
    unverified = make_member(me.organization, "new", role="driver", verified=False)
    client.force_login(me.user)
    for other in (stranger, unverified, me):
        assert client.get(reverse("matching:detail", args=[other.pk])).status_code == 404
    client.force_login(unverified.user)
    assert client.get(reverse("matching:detail", args=[near.pk])).status_code == 403
