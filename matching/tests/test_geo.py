from decimal import Decimal
from unittest import mock

import pytest
import requests
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from matching.geo import geocode_postal_code, update_home_location
from matching.models import GeocodeCache


def fake_response(payload):
    resp = mock.Mock()
    resp.json.return_value = payload
    resp.raise_for_status.return_value = None
    return resp


@pytest.fixture
def enabled(settings):
    settings.GEOCODING_ENABLED = True


@pytest.mark.django_db
def test_success_is_cached(enabled):
    with mock.patch(
        "matching.geo.requests.get",
        return_value=fake_response([{"lat": "43.9455", "lon": "-78.8964"}]),
    ) as get:
        assert geocode_postal_code("l1g0c5") == (Decimal("43.945500"), Decimal("-78.896400"))
        assert geocode_postal_code("L1G 0C5") == (Decimal("43.945500"), Decimal("-78.896400"))
    assert get.call_count == 1
    kwargs = get.call_args.kwargs
    assert kwargs["timeout"] == 10
    assert "User-Agent" in kwargs["headers"]
    assert GeocodeCache.objects.get().postal_code == "L1G 0C5"


@pytest.mark.django_db
def test_falls_back_to_postal_area(enabled):
    responses = [fake_response([]), fake_response([{"lat": "43.9", "lon": "-78.8"}])]
    with mock.patch("matching.geo.requests.get", side_effect=responses) as get:
        assert geocode_postal_code("L1G 0C5") is not None
    assert get.call_args_list[1].kwargs["params"]["postalcode"] == "L1G"


@pytest.mark.django_db
def test_network_error_returns_none_and_is_not_cached(enabled):
    with mock.patch("matching.geo.requests.get", side_effect=requests.ConnectionError("down")):
        assert geocode_postal_code("L1G 0C5") is None
    assert not GeocodeCache.objects.exists()


@pytest.mark.django_db
def test_disabled_never_calls_network():
    with mock.patch("matching.geo.requests.get") as get:
        assert geocode_postal_code("L1G 0C5") is None
    get.assert_not_called()


@pytest.mark.django_db
def test_profile_edit_updates_home_location(client, enabled):
    member = make_member(make_org())
    client.force_login(member.user)
    with mock.patch(
        "matching.geo.requests.get", return_value=fake_response([{"lat": "43.8", "lon": "-79.2"}])
    ):
        client.post(
            reverse("accounts:profile_edit"),
            {"campus": member.campus.pk, "role": "rider", "home_postal_code": "M1B 2K3"},
        )
    member.refresh_from_db()
    assert member.home_lat == Decimal("43.800000")
    assert member.home_lng == Decimal("-79.200000")


@pytest.mark.django_db
def test_update_home_location_clears_unknown():
    member = make_member(make_org(), home_lat=Decimal("1"), home_lng=Decimal("1"))
    update_home_location(member)
    member.refresh_from_db()
    assert member.home_lat is None


@pytest.mark.django_db
def test_blank_postal_code_never_calls_network(enabled):
    with mock.patch("matching.geo.requests.get") as get:
        assert geocode_postal_code("") is None
    get.assert_not_called()
    assert not GeocodeCache.objects.exists()
