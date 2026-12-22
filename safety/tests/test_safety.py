import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.models import CarpoolRequest
from carpools.services import accept_request
from matching.services import candidates_for
from safety.models import Block, Report
from safety.services import block


@pytest.fixture
def pair():
    org = make_org("uoft")
    return make_member(org, "dana", role="driver"), make_member(org, "rio")


def ask(sender, receiver):
    return CarpoolRequest.objects.create(sender=sender, receiver=receiver)


@pytest.mark.django_db
@pytest.mark.parametrize("driver_blocks", [True, False])
def test_block_hides_both_ways_and_ends_rides(client, pair, driver_blocks):
    driver, rider = pair
    carpool = accept_request(ask(rider, driver))
    waiting = ask(driver, rider)
    blocker, blocked = (driver, rider) if driver_blocks else (rider, driver)
    client.force_login(blocker.user)
    url = reverse("safety:block", args=[blocked.pk])
    client.get(url)
    assert not Block.objects.exists()  # opening the page changes nothing
    assert client.post(url).status_code == 302
    client.post(url)  # twice is harmless
    assert Block.objects.count() == 1
    assert not candidates_for(driver).exists() and not candidates_for(rider).exists()
    assert not carpool.members.exists()
    waiting.refresh_from_db()
    assert waiting.status == "cancelled"
    client.force_login(blocked.user)
    response = client.post(reverse("carpools:send_request", args=[blocker.pk]))
    assert response.status_code == 404


@pytest.mark.django_db
def test_unblock(client, pair):
    driver, rider = pair
    block(rider, driver)
    unblock = reverse("safety:unblock", args=[driver.pk])
    client.force_login(driver.user)
    assert client.post(reverse("safety:unblock", args=[rider.pk])).status_code == 404
    assert "Rio" not in client.get(reverse("safety:blocked")).content.decode()
    client.force_login(rider.user)
    assert "Dana" in client.get(reverse("safety:blocked")).content.decode()
    assert client.get(unblock).status_code == 405
    client.post(unblock)
    assert candidates_for(rider).get() == driver


@pytest.mark.django_db
def test_report_and_block(client, pair):
    driver, rider = pair
    client.force_login(rider.user)
    url = reverse("safety:report", args=[driver.pk])
    assert client.post(url, {"reason": "nonsense"}).status_code == 200
    client.post(url, {"reason": "unsafe", "details": "Too fast", "also_block": "on"})
    report = Report.objects.get()
    assert (report.reporter, report.reported, report.status) == (rider, driver, "open")
    assert Block.objects.filter(blocker=rider, blocked=driver).exists()
    rider.user.delete()
    report.refresh_from_db()
    assert report.reporter is None


@pytest.mark.django_db
def test_strangers_cannot_be_reported_or_blocked(client, pair):
    _, rider = pair
    stranger = make_member(make_org("yorku"), "stranger", role="driver")
    client.force_login(rider.user)
    for name in ("safety:report", "safety:block"):
        assert client.get(reverse(name, args=[stranger.pk])).status_code == 404
        assert client.get(reverse(name, args=[rider.pk])).status_code == 404


@pytest.mark.django_db
def test_someone_who_wrote_can_be_reported_after_changing_campus(client, pair):
    driver, rider = pair
    ask(driver, rider)
    driver.campus = None
    driver.save()
    client.force_login(rider.user)
    assert "Report Dana" in client.get(reverse("safety:report", args=[driver.pk])).content.decode()
