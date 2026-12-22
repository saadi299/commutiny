from io import StringIO

import pytest
from django.core.management import call_command
from django.urls import reverse

from accounts.models import MemberProfile
from accounts.tests.factories import make_member, make_org
from carpools.demo import seed_demo_carpools
from carpools.models import Carpool, CarpoolMember, CarpoolRequest
from carpools.services import CannotAccept, accept_request


@pytest.fixture
def scene():
    org = make_org("uoft")
    driver = make_member(org, "dana", role="driver", phone="416 555 0100")
    r1 = make_member(org, "rio", phone="416 555 0111")
    r2 = make_member(org, "ravi", phone="416 555 0122")
    carpool = Carpool.objects.create(driver=driver, campus=driver.campus)
    for rider in (r1, r2):
        CarpoolMember.objects.create(carpool=carpool, profile=rider)
    return driver, r1, r2, carpool


def page(client, member):
    client.force_login(member.user)
    return client.get(reverse("carpools:list")).content.decode()


def riders(carpool):
    return set(carpool.members.values_list("profile__user__first_name", flat=True))


@pytest.mark.django_db
def test_full_carpool_refuses_new_rider(scene):
    driver, r1, _, carpool = scene
    Carpool.objects.update(seats=2)
    late = make_member(driver.organization, "late")
    req = CarpoolRequest.objects.create(sender=late, receiver=driver)
    with pytest.raises(CannotAccept, match="full"):
        accept_request(req)
    req.refresh_from_db()
    assert req.status == "pending" and riders(carpool) == {"Rio", "Ravi"}
    accept_request(CarpoolRequest.objects.create(sender=r1, receiver=driver))  # already in it
    Carpool.objects.update(seats=3)
    accept_request(req)
    assert "Late" in riders(carpool)


@pytest.mark.django_db
def test_driver_changes_seats(client, scene):
    driver, r1, _, carpool = scene
    url = reverse("carpools:seats", args=[carpool.pk])
    client.force_login(driver.user)
    for value, expected in [("5", 5), ("1", 5), ("0", 5), ("8", 5), ("x", 5), ("2", 2)]:
        client.post(url, {"seats": value})
        carpool.refresh_from_db()
        assert carpool.seats == expected
    assert "Seats: 2 of 2 taken" in page(client, driver)
    client.force_login(r1.user)
    assert client.post(url, {"seats": "4"}).status_code == 404


@pytest.mark.django_db
def test_rider_leaves(client, scene):
    driver, r1, _, carpool = scene
    url = reverse("carpools:leave", args=[carpool.pk])
    client.force_login(driver.user)
    assert client.post(url).status_code == 404  # the driver is not a rider
    client.force_login(r1.user)
    assert "Leave Dana" in client.get(url).content.decode()
    assert riders(carpool) == {"Rio", "Ravi"}  # opening the page changes nothing
    client.post(url)
    assert riders(carpool) == {"Ravi"}
    assert "no-carpools" in page(client, r1)


@pytest.mark.django_db
def test_only_driver_removes_riders_and_ends(client, scene):
    driver, r1, r2, carpool = scene
    remove = reverse("carpools:remove_rider", args=[carpool.pk, r2.pk])
    end = reverse("carpools:end", args=[carpool.pk])
    client.force_login(r1.user)
    assert client.post(remove).status_code == client.post(end).status_code == 404
    client.force_login(driver.user)
    client.get(remove), client.get(end)
    assert riders(carpool) == {"Rio", "Ravi"}
    client.post(remove)
    assert riders(carpool) == {"Rio"}
    client.post(end)
    assert not Carpool.objects.exists()


@pytest.mark.django_db
def test_contact_details_only_between_driver_and_rider(client, scene):
    driver, r1, r2, _ = scene
    as_driver = page(client, driver)
    assert r1.user.email in as_driver and r2.phone in as_driver
    as_rider = page(client, r1)
    assert driver.user.email in as_rider and driver.phone in as_rider
    assert r2.user.email not in as_rider and r2.phone not in as_rider


@pytest.mark.django_db
def test_contact_details_hidden_while_pending(client, scene):
    driver, *_ = scene
    asker = make_member(driver.organization, "asker", phone="416 555 0199")
    CarpoolRequest.objects.create(sender=asker, receiver=driver)
    client.force_login(driver.user)
    html = client.get(reverse("carpools:inbox")).content.decode()
    assert "Asker" in html and asker.user.email not in html and asker.phone not in html


@pytest.mark.django_db
@pytest.mark.parametrize(
    "typed,saved",
    [("(416) 555-0123", "416 555 0123"), ("+1 416.555.0123", "416 555 0123"), ("", "")],
)
def test_phone_is_tidied(client, scene, typed, saved):
    driver, *_ = scene
    client.force_login(driver.user)
    data = {"campus": driver.campus_id, "role": "driver", "home_postal_code": "M1C 1A4"}
    url = reverse("accounts:profile_edit")
    assert client.post(url, {**data, "phone": "12345"}).status_code == 200  # refused
    assert client.post(url, {**data, "phone": typed}).status_code == 302
    driver.refresh_from_db()
    assert driver.phone == saved


@pytest.mark.django_db
def test_seeded_carpools(settings):
    settings.DEBUG = True
    call_command("seed", stdout=StringIO())
    me = MemberProfile.objects.get(user__username="demo.student1@ontariotechu.net")
    assert me.driven_carpools.get().members.count() == 2
    assert me.received_requests.filter(status="pending").count() == 1
    before = CarpoolRequest.objects.count(), CarpoolMember.objects.count()
    seed_demo_carpools(StringIO())
    assert (CarpoolRequest.objects.count(), CarpoolMember.objects.count()) == before
