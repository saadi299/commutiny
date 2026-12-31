from datetime import time
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.models import CarpoolRequest
from matching.models import MatchCache
from matching.services import candidates_for, ranked_matches
from timetables.models import ClassBlock

HOME = {"home_lat": Decimal("43.7"), "home_lng": Decimal("-79.4")}


def allow(org, value=True):
    org.allow_cross_org = value
    org.save()


@pytest.fixture
def pair():
    """Two people at different organizations about 1 km apart who all said yes."""
    a = make_org("uoft", lat="43.660000")
    b = make_org("tmu", lat="43.670000")
    allow(a), allow(b)
    return (
        make_member(a, "me", role="both", cross_org=True, **HOME),
        make_member(b, "neighbour", role="driver", cross_org=True, **HOME),
    )


def meet(a, b):
    a.refresh_from_db(), b.refresh_from_db()
    there, back = b in candidates_for(a), a in candidates_for(b)
    assert there is back  # always the same in both directions
    assert bool(ranked_matches(a)) is there
    return there


@pytest.mark.django_db
def test_everyone_must_say_yes(pair):
    me, other = pair
    assert meet(me, other)
    for member in pair:
        member.cross_org = False
        member.save()
        assert not meet(me, other)
        member.cross_org = True
        member.save()
        assert meet(me, other)
        allow(member.organization, False)
        assert not meet(me, other)
        allow(member.organization)
        assert meet(me, other)


@pytest.mark.django_db
def test_only_nearby_campuses(pair):
    me, other = pair
    campus = other.campus
    campus.lat = Decimal("43.760000")  # about 11 km
    campus.save()
    assert not meet(me, other)


@pytest.mark.django_db
def test_ordinary_members_unaffected(pair):
    me, other = pair
    classmate = make_member(me.organization, "classmate", role="driver")
    assert other not in candidates_for(classmate) and classmate not in candidates_for(other)
    assert classmate in candidates_for(me)


@pytest.mark.django_db
def test_request_across_organizations(client, pair):
    me, other = pair
    client.force_login(me.user)
    html = client.get(reverse("matching:list")).content.decode()
    assert "Neighbour" in html and "TMU" in html
    client.post(reverse("carpools:send_request", args=[other.pk]))
    req = CarpoolRequest.objects.get()
    req.status = "declined"
    req.clean()
    client.force_login(other.user)
    client.post(reverse("carpools:respond", args=[req.pk, "accept"]))
    assert other.driven_carpools.get().members.get().profile == me
    other.cross_org = False
    with pytest.raises(ValidationError):
        CarpoolRequest(sender=me, receiver=other).clean()


@pytest.mark.django_db
def test_profile_option_only_when_organization_allows(client, pair):
    me, _ = pair
    url = reverse("accounts:profile_edit")
    client.force_login(me.user)
    assert "cross_org" in client.get(url).content.decode()
    allow(me.organization, False)
    assert "cross_org" not in client.get(url).content.decode()


@pytest.mark.django_db
def test_only_admin_switches_organization(client, pair):
    me, _ = pair
    url = reverse("dashboard:cross_org")
    client.force_login(me.user)
    assert client.post(url, {"allow": "no"}).status_code == 404
    me.is_org_admin = True
    me.save()
    for answer, expected in (("no", False), ("yes", True)):
        client.post(url, {"allow": answer})
        me.organization.refresh_from_db()
        assert me.organization.allow_cross_org is expected


@pytest.mark.django_db
def test_class_change_at_another_organization_clears_cross_org_matches(pair):
    me, other = pair
    ranked_matches(me)
    assert MatchCache.objects.filter(profile=me).exists()
    ClassBlock.objects.create(
        profile=other,
        course_code="C",
        weekday=0,
        start_time=time(9),
        end_time=time(15),
        campus=other.campus,
    )
    assert not MatchCache.objects.filter(profile=me).exists()


@pytest.mark.django_db
def test_class_change_by_ordinary_member_keeps_other_organizations_cache(pair):
    me, other = pair
    classmate = make_member(other.organization, "classmate", role="driver")
    ranked_matches(me)
    ClassBlock.objects.create(
        profile=classmate,
        course_code="C",
        weekday=0,
        start_time=time(9),
        end_time=time(15),
        campus=other.campus,
    )
    assert MatchCache.objects.filter(profile=me).exists()
