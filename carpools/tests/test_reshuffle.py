from datetime import time, timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from accounts.tests.factories import make_member, make_org
from carpools.models import CarpoolRequest
from carpools.services import accept_request
from matching.models import MatchChange, MatchingPreference
from matching.services import ranked_matches, recent_changes
from timetables.changes import detect_commute_changes
from timetables.models import ClassBlock, CommuteChange


def add(member, weekday, start=time(9), end=time(15)):
    return ClassBlock.objects.create(
        profile=member,
        course_code="C",
        weekday=weekday,
        start_time=start,
        end_time=end,
        campus=member.campus,
    )


@pytest.fixture
def org():
    return make_org("uoft")


@pytest.fixture
def pair(org):
    driver, rider = make_member(org, "dana", role="driver"), make_member(org, "rio")
    add(driver, 0)
    add(rider, 0)
    return driver, rider


@pytest.fixture
def carpool(pair):
    driver, rider = pair
    return accept_request(CarpoolRequest.objects.create(sender=rider, receiver=driver))


# Commute changes (7.3)


@pytest.mark.django_db
def test_only_real_commute_changes_are_detected(pair):
    driver, _ = pair
    assert detect_commute_changes(driver) == []  # first look
    block = driver.classes.get()
    block.course_code = "RENAMED"
    block.save()
    assert detect_commute_changes(driver) == []
    block.end_time = time(16)
    block.save()
    add(driver, 2)
    assert [c.summary for c in detect_commute_changes(driver)] == [
        "Monday is now 09:00–16:00 (was 09:00–15:00)",
        "now on campus on Wednesday, 09:00–15:00",
    ]
    assert detect_commute_changes(driver) == []
    block.delete()
    assert [c.summary for c in detect_commute_changes(driver)] == ["no longer on campus on Monday"]


# Carpools (7.5)


def carpools_page(client, member):
    client.force_login(member.user)
    return client.get(reverse("carpools:list")).content.decode()


@pytest.mark.django_db
def test_partners_see_changes_and_misfit(client, pair, carpool):
    driver, rider = pair
    assert "misfit" not in carpools_page(client, rider)
    block = driver.classes.get()
    block.weekday = 3
    block.save()
    as_rider, as_driver = carpools_page(client, rider), carpools_page(client, driver)
    assert "Dana: no longer on campus on Monday" in as_rider
    assert "You and Dana share no commute day right now." in as_rider
    assert "You and Rio share no commute day right now." in as_driver
    assert "commute-news" not in as_driver  # not news to the person who changed it


@pytest.mark.django_db
def test_riders_do_not_see_each_others_changes(client, org, pair, carpool):
    driver, rider = pair
    other = make_member(org, "ravi")
    add(other, 0)
    accept_request(CarpoolRequest.objects.create(sender=other, receiver=driver))
    add(other, 4)
    assert "Ravi: now on campus on Friday" in carpools_page(client, driver)
    assert "Friday" not in carpools_page(client, rider)


# Matches (7.4, 7.8)


@pytest.mark.django_db
def test_match_changes(client, org, pair):
    driver, rider = pair
    ranked_matches(rider)
    assert recent_changes(rider) == []  # first look
    newcomer = make_member(org, "newt", role="driver")
    add(newcomer, 0)
    add(rider, 1)
    add(driver, 1)
    client.force_login(rider.user)
    html = client.get(reverse("matching:changes")).content.decode()
    assert "is a new match (12/100)" in html and "Newt" in html
    assert "is now a better match (12 to 24)" in html
    driver.classes.all().delete()
    for change in (driver.classes.all(), newcomer.classes.filter(weekday=0)):
        change.delete()
    ranked = {m.profile for m in ranked_matches(rider)}
    assert ranked == set()
    assert {c.kind for c in recent_changes(rider)} == {"gone"}
    assert "What changed (2)" in client.get(reverse("matching:list")).content.decode()


@pytest.mark.django_db
def test_changes_hide_people_no_longer_allowed_and_old_news(org, pair):
    driver, rider = pair
    MatchChange.objects.create(
        profile=rider, other=driver, new_score=50, detected_at=timezone.now()
    )
    assert len(recent_changes(rider)) == 1
    driver.is_verified = False
    driver.save()
    assert recent_changes(rider) == []
    driver.is_verified = True
    driver.save()
    MatchChange.objects.update(detected_at=timezone.now() - timedelta(days=15))
    assert recent_changes(rider) == []


@pytest.mark.django_db
def test_own_preferences_are_not_news(pair):
    driver, rider = pair
    ranked_matches(rider)
    MatchingPreference.objects.create(profile=rider, min_shared_days=3)
    assert ranked_matches(rider) == []
    assert recent_changes(rider) == []


# Nightly command (7.7)


@pytest.mark.django_db
def test_reshuffle_command(pair, carpool):
    driver, rider = pair

    def run():
        out = StringIO()
        call_command("reshuffle", stdout=out)
        return out.getvalue().strip()

    quiet = "0 commute changes, 0 match changes, 0 riders who no longer fit their carpool."
    assert run() == quiet
    block = driver.classes.get()
    ClassBlock.objects.filter(pk=block.pk).update(weekday=3)  # no signal: still noticed
    assert run() == "2 commute changes, 2 match changes, 1 riders who no longer fit their carpool."
    CommuteChange.objects.update(detected_at=timezone.now() - timedelta(days=15))
    run()
    assert not CommuteChange.objects.exists()
