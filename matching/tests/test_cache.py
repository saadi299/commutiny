from datetime import time, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from accounts.tests.factories import make_member, make_org
from matching.cache import MAX_AGE
from matching.models import MatchCache
from matching.services import calculate_entries, ranked_matches
from timetables.models import ClassBlock


def add(member, weekday=0):
    return ClassBlock.objects.create(
        profile=member,
        course_code="C",
        weekday=weekday,
        start_time=time(9),
        end_time=time(15),
        campus=member.campus,
    )


@pytest.fixture
def pair():
    org = make_org()
    me, mate = make_member(org, "me", role="both"), make_member(org, "mate", role="driver")
    add(me)
    add(mate)
    return me, mate


@pytest.mark.django_db
def test_second_view_does_not_recalculate(pair, monkeypatch):
    me, mate = pair
    first = ranked_matches(me)
    monkeypatch.setattr(
        "matching.services.calculate_entries", lambda p: pytest.fail("recalculated")
    )
    assert ranked_matches(me) == first
    assert first[0].profile == mate


@pytest.mark.django_db
def test_other_members_class_change_updates_matches(pair):
    me, mate = pair
    assert ranked_matches(me)[0].shared_days == [0]
    add(me, 1)
    block = add(mate, 1)
    assert ranked_matches(me)[0].shared_days == [0, 1]
    block.delete()
    assert ranked_matches(me)[0].shared_days == [0]


@pytest.mark.django_db
def test_new_and_moved_members_update_matches(pair):
    me, mate = pair
    ranked_matches(me)
    mate.home_lat, mate.home_lng = Decimal("43.7"), Decimal("-79.4")
    mate.save()
    me.home_lat, me.home_lng = Decimal("43.7"), Decimal("-79.4")
    me.save()
    assert ranked_matches(me)[0].score == 52
    add(make_member(me.organization, "new", role="driver"))
    assert len(ranked_matches(me)) == 2


@pytest.mark.django_db
def test_stale_cache_never_shows_someone_no_longer_allowed(pair):
    me, mate = pair
    ranked_matches(me)
    type(mate).objects.filter(pk=mate.pk).update(is_verified=False)  # no signal
    assert MatchCache.objects.filter(profile=me).exists()
    assert ranked_matches(me) == []


@pytest.mark.django_db
def test_deleted_member_disappears(pair):
    me, mate = pair
    ranked_matches(me)
    mate.user.delete()
    assert ranked_matches(me) == []


@pytest.mark.django_db
def test_old_cache_expires(pair):
    me, _ = pair
    MatchCache.objects.create(
        profile=me, entries=[], computed_at=timezone.now() - MAX_AGE - timedelta(seconds=1)
    )
    assert len(ranked_matches(me)) == 1


@pytest.mark.django_db
def test_query_count_does_not_grow(pair, django_assert_num_queries):
    me, _ = pair
    with django_assert_num_queries(4):
        calculate_entries(me)
    for i in range(10):
        add(make_member(me.organization, f"m{i}", role="driver"))
    with django_assert_num_queries(4):
        assert len(calculate_entries(me)) == 11
    ranked_matches(me)
    with django_assert_num_queries(4):  # cache, who is allowed, people shown, ratings
        ranked_matches(me)
