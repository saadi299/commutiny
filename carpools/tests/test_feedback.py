import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.feedback import positive_tag_counts, private_feedback
from carpools.models import CarpoolRequest, Rating


@pytest.fixture
def pair():
    org = make_org("uoft")
    driver, rider = make_member(org, "dana", role="driver"), make_member(org, "rio")
    CarpoolRequest.objects.create(sender=rider, receiver=driver, status="accepted")
    return driver, rider


def rate_url(member):
    return reverse("carpools:rate", args=[member.pk])


@pytest.mark.django_db
def test_rating_saves_tags_and_a_tidy_comment(client, pair):
    driver, rider = pair
    client.force_login(rider.user)
    response = client.post(
        rate_url(driver),
        {"stars": "4", "good": ["on_time", "friendly"], "bad": ["late"], "comment": "  ok   ride "},
    )
    assert response.status_code == 302
    rating = Rating.objects.get()
    assert rating.tags == "on_time,friendly,late"
    assert rating.comment == "ok ride"
    form = client.get(rate_url(driver)).context["form"]
    assert form["good"].initial == ["on_time", "friendly"]
    assert form["bad"].initial == ["late"]


@pytest.mark.django_db
def test_unknown_tags_are_refused(client, pair):
    driver, rider = pair
    client.force_login(rider.user)
    response = client.post(rate_url(driver), {"stars": "4", "good": ["hacker"]})
    assert response.status_code == 200
    assert not Rating.objects.exists()


@pytest.mark.django_db
def test_only_people_who_rode_together_can_leave_feedback(client, pair):
    driver, _ = pair
    stranger = make_member(driver.organization, "sam")
    client.force_login(stranger.user)
    assert client.post(rate_url(driver), {"stars": "1", "bad": ["rude"]}).status_code == 404


@pytest.mark.django_db
def test_praise_needs_three_ratings_and_hides_negative_tags(pair):
    driver, rider = pair
    org = driver.organization
    raters = [rider, make_member(org, "a1"), make_member(org, "a2")]
    Rating.objects.create(rater=raters[0], rated=driver, stars=5, tags="on_time,late")
    Rating.objects.create(rater=raters[1], rated=driver, stars=5, tags="on_time")
    assert positive_tag_counts([driver.pk]) == {}
    Rating.objects.create(rater=raters[2], rated=driver, stars=4, tags="friendly,rude")
    assert positive_tag_counts([driver.pk]) == {driver.pk: [("On time", 2), ("Friendly", 1)]}


@pytest.mark.django_db
def test_private_feedback_lists_problems_and_comments_only(pair):
    driver, rider = pair
    other = make_member(driver.organization, "olly")
    Rating.objects.create(rater=rider, rated=driver, stars=2, tags="late")
    Rating.objects.create(rater=other, rated=driver, stars=5, tags="on_time")
    assert [r.rater for r in private_feedback(driver.organization)] == [rider]


@pytest.mark.django_db
def test_rated_member_never_sees_private_feedback(client, pair):
    driver, rider = pair
    Rating.objects.create(rater=rider, rated=driver, stars=2, tags="rude", comment="secret note")
    client.force_login(driver.user)
    for name in ("carpools:list", "accounts:profile", "matching:list"):
        html = client.get(reverse(name)).content.decode()
        assert "secret note" not in html and "Rude" not in html


@pytest.mark.django_db
def test_org_admins_see_private_feedback(client, pair):
    driver, rider = pair
    admin = make_member(driver.organization, "boss", is_org_admin=True)
    Rating.objects.create(rater=rider, rated=driver, stars=2, tags="rude", comment="secret note")
    client.force_login(admin.user)
    html = client.get(reverse("dashboard:reports")).content.decode()
    assert 'data-testid="private-feedback"' in html
    assert "secret note" in html and "Rude or disrespectful" in html
