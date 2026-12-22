import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.models import CarpoolRequest, Rating
from carpools.ratings import ratings_of


@pytest.fixture
def pair():
    org = make_org("uoft")
    driver, rider = make_member(org, "dana", role="driver"), make_member(org, "rio")
    CarpoolRequest.objects.create(sender=rider, receiver=driver, status="accepted")
    return driver, rider


def url(member):
    return reverse("carpools:rate", args=[member.pk])


@pytest.mark.django_db
def test_partners_rate_each_other_once(client, pair):
    driver, rider = pair
    client.force_login(rider.user)
    assert client.get(url(driver)).status_code == 200
    assert client.post(url(driver), {"stars": "2"}).status_code == 302
    client.post(url(driver), {"stars": "5"})
    client.post(url(driver), {"stars": "6"})
    assert list(Rating.objects.values_list("rater", "rated", "stars")) == [(rider.pk, driver.pk, 5)]


@pytest.mark.django_db
def test_only_accepted_partners_can_rate(client, pair):
    driver, rider = pair
    hopeful = make_member(driver.organization, "hope")
    CarpoolRequest.objects.create(sender=hopeful, receiver=driver)
    client.force_login(hopeful.user)
    for other in (driver, rider, hopeful):
        assert client.post(url(other), {"stars": "1"}).status_code == 404
    assert not Rating.objects.exists()


@pytest.mark.django_db
def test_average_appears_from_three_ratings(client, pair):
    driver, rider = pair
    driver.home_lat = rider.home_lat = "43.7"
    driver.home_lng = rider.home_lng = "-79.4"
    driver.save(), rider.save()
    raters = [make_member(driver.organization, f"r{i}") for i in range(3)]
    client.force_login(rider.user)
    for i, (rater, stars) in enumerate(zip(raters, (5, 4, 4), strict=True), start=1):
        Rating.objects.create(rater=rater, rated=driver, stars=stars)
        shown = i == 3
        assert bool(ratings_of([driver.pk])) is shown
        for page in (reverse("matching:list"), reverse("matching:detail", args=[driver.pk])):
            assert ("★ 4.3 from 3 ratings" in client.get(page).content.decode()) is shown
