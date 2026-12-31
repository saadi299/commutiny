import json
from decimal import Decimal

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.models import Carpool, CarpoolMember
from matching.map import AREA_RADIUS_M, approximate, carpool_map, match_map
from matching.services import ranked_matches

HOME = {"home_lat": Decimal("43.712345"), "home_lng": Decimal("-79.398765")}


def test_approximate_rounds_to_about_a_kilometre():
    assert approximate(Decimal("43.712345"), Decimal("-79.398765")) == [43.71, -79.4]
    assert approximate(None, Decimal("1")) is None


@pytest.mark.django_db
def test_match_map_never_contains_exact_home_points():
    org = make_org("otu")
    me = make_member(org, "me", role="both", **HOME)
    make_member(org, "mate", role="both", **HOME)
    data = match_map(me, ranked_matches(me))
    assert data["campus"]["name"] == me.campus.name
    assert data["me"] == [43.71, -79.4]
    assert data["people"][0]["point"] == [43.71, -79.4]
    assert data["people"][0]["name"] == "Mate"
    assert data["radius"] == AREA_RADIUS_M
    assert "43.712345" not in json.dumps(data)


@pytest.mark.django_db
def test_people_without_a_home_location_are_left_off():
    org = make_org("otu")
    me = make_member(org, "me", role="both", **HOME)
    make_member(org, "nohome", role="both")
    assert match_map(me, ranked_matches(me))["people"] == []


@pytest.mark.django_db
def test_carpool_map_shows_everyone_but_you():
    org = make_org("otu")
    driver = make_member(org, "dana", role="driver", **HOME)
    rider = make_member(org, "rio", **HOME)
    carpool = Carpool.objects.create(driver=driver, campus=driver.campus)
    CarpoolMember.objects.create(carpool=carpool, profile=rider)
    data = carpool_map(rider, carpool)
    assert [p["role"] for p in data["people"]] == ["driver"]
    assert data["campus"]["name"] == driver.campus.name


@pytest.mark.django_db
def test_matches_page_includes_the_map(client):
    org = make_org("otu")
    me = make_member(org, "me", role="both", **HOME)
    make_member(org, "mate", role="both", **HOME)
    client.force_login(me.user)
    html = client.get(reverse("matching:list")).content.decode()
    assert 'data-testid="match-map"' in html
    assert 'id="match-map-data"' in html
    assert "vendor/leaflet/leaflet.js" in html
    assert 'data-person="' in html


@pytest.mark.django_db
def test_carpools_page_has_one_map_per_carpool(client):
    org = make_org("otu")
    driver = make_member(org, "dana", role="driver", **HOME)
    carpool = Carpool.objects.create(driver=driver, campus=driver.campus)
    client.force_login(driver.user)
    html = client.get(reverse("carpools:list")).content.decode()
    assert f'id="carpool-map-{carpool.pk}"' in html
    assert f'data-map="carpool-map-{carpool.pk}"' in html


@pytest.mark.django_db
def test_member_without_a_campus_gets_no_campus_on_the_map():
    org = make_org("otu")
    me = make_member(org, "me", role="both", **HOME)
    me.campus = None
    me.save()
    data = match_map(me, [])
    assert data["campus"] is None
    assert data["me"] == [43.71, -79.4]
