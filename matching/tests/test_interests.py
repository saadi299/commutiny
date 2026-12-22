import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from matching.interests import icebreaker, interest_points, shared_hobbies
from matching.services import match_with, score_from, with_interests

HOME = {"home_lat": "43.700000", "home_lng": "-79.400000"}


@pytest.fixture
def org(db):
    return make_org("otu")


def test_shared_hobbies_ignore_case_and_keep_my_spelling(org):
    a = make_member(org, "ana", hobbies="Chess, Hiking, Jazz")
    b = make_member(org, "ben", hobbies="hiking, chess, Soccer")
    assert shared_hobbies(a, b) == ["Chess", "Hiking"]


def test_points_for_hobbies_are_capped_and_program_adds_more(org):
    a = make_member(org, "ana", hobbies="A1, B1, C1, D1", program="Nursing")
    b = make_member(org, "ben", hobbies="a1, b1, c1, d1", program="nursing")
    assert interest_points(a, b) == 9 + 3
    c = make_member(org, "cat", department="Science")
    d = make_member(org, "dan", department="Science")
    assert interest_points(c, d) == 2


def test_icebreaker_lines(org):
    a = make_member(org, "ana", hobbies="Chess, Hiking", program="Nursing")
    b = make_member(org, "ben", hobbies="hiking, chess", program="Nursing")
    assert icebreaker(a, b) == "You both like chess and hiking and study Nursing."
    c = make_member(org, "cat", program="Biology")
    d = make_member(org, "dan", program="Biology")
    assert icebreaker(c, d) == "You both study Biology."
    assert icebreaker(a, c) == ""


def test_bonus_never_turns_a_zero_into_a_match_and_caps_at_100(org):
    a = make_member(org, "ana", hobbies="Chess", program="Nursing")
    b = make_member(org, "ben", hobbies="chess", program="Nursing")
    assert with_interests(0, a, b) == 0
    assert with_interests(98, a, b) == 100


def test_match_score_includes_the_bonus(org):
    a = make_member(org, "ana", role="both", hobbies="Chess", **HOME)
    b = make_member(org, "ben", role="both", hobbies="chess", **HOME)
    match = match_with(a, b)
    assert match.score == score_from([], 0.0) + 3
    assert match.icebreaker == "You both like chess."


@pytest.mark.django_db
def test_icebreaker_shows_on_matches_and_detail(client, org):
    a = make_member(org, "ana", role="both", hobbies="Chess", **HOME)
    b = make_member(org, "ben", role="both", hobbies="chess", **HOME)
    client.force_login(a.user)
    assert 'data-testid="icebreaker"' in client.get(reverse("matching:list")).content.decode()
    html = client.get(reverse("matching:detail", args=[b.pk])).content.decode()
    assert "You both like chess." in html
    assert 'data-testid="interest-points">+3 bonus points' in html
