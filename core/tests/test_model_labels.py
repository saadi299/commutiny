"""The text each model shows for a row in Django admin and in log messages.

Admins pick rows by these labels, so each one must name the member(s)
involved and stay readable. Every label is built from a fresh row so the
test fails if a field it relies on is renamed.
"""

import datetime

import pytest
from django.utils import timezone

from accounts.tests.factories import make_member, make_org
from carpools.models import Carpool, CarpoolMember, Rating
from matching.models import (
    GeocodeCache,
    MatchCache,
    MatchChange,
    MatchingPreference,
    MatchSnapshot,
)
from safety.models import Block, Report
from timetables.models import CommuteChange, CommuteSnapshot


@pytest.fixture
def pair():
    org = make_org("uoft")
    return make_member(org, "ann", role="driver"), make_member(org, "ben")


@pytest.mark.django_db
def test_matching_labels(pair):
    ann, ben = pair
    assert str(GeocodeCache.objects.create(postal_code="M5S 1A1")) == "M5S 1A1"
    assert (
        str(MatchingPreference.objects.create(profile=ann))
        == "Matching preferences of ann@uoft.ca (uoft)"
    )
    cache = MatchCache.objects.create(profile=ann, computed_at=timezone.now())
    assert str(cache) == "Cached matches of ann@uoft.ca (uoft)"
    change = MatchChange.objects.create(
        profile=ann, other=ben, old_score=40, new_score=75, detected_at=timezone.now()
    )
    assert str(change) == "ann@uoft.ca (uoft) and ben@uoft.ca (uoft): 40 to 75"
    assert str(MatchSnapshot.objects.create(profile=ann)) == "Match scores of ann@uoft.ca (uoft)"


@pytest.mark.django_db
def test_carpool_labels(pair):
    ann, ben = pair
    carpool = Carpool.objects.create(campus=ann.campus, driver=ann)
    assert str(carpool) == "Ann's carpool to Campus 0"
    member = CarpoolMember.objects.create(carpool=carpool, profile=ben)
    assert str(member) == "ben@uoft.ca (uoft) in Ann's carpool to Campus 0"
    rating = Rating.objects.create(rater=ben, rated=ann, stars=5)
    assert str(rating) == "ben@uoft.ca (uoft) rated ann@uoft.ca (uoft): 5"


@pytest.mark.django_db
def test_safety_labels(pair):
    ann, ben = pair
    assert str(Block.objects.create(blocker=ann, blocked=ben)) == (
        "ann@uoft.ca (uoft) blocked ben@uoft.ca (uoft)"
    )
    report = Report.objects.create(reporter=ann, reported=ben, reason="noshow")
    assert str(report) == "Repeatedly did not show up (open)"


@pytest.mark.django_db
def test_timetable_labels(pair):
    ann, _ = pair
    snapshot = CommuteSnapshot.objects.create(profile=ann)
    assert str(snapshot) == f"Commute of ann@uoft.ca (uoft) on {snapshot.taken_at:%Y-%m-%d}"
    change = CommuteChange.objects.create(
        profile=ann,
        weekday=0,
        new_arrive=datetime.time(9, 0),
        new_leave=datetime.time(15, 0),
    )
    assert str(change) == f"ann@uoft.ca (uoft): {change.summary}"
    assert change.summary.startswith("now on campus on ")
