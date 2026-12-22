from datetime import time

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework.authtoken.models import Token

from accounts.forms import StyledSetPasswordForm
from accounts.tests.factories import make_member, make_org
from timetables.models import ClassBlock

ME, CLASSES, MATCHES = (reverse(f"api:{n}") for n in ("me", "timetable-list", "matches"))


@pytest.fixture(autouse=True)
def _fresh_throttle():
    cache.clear()


@pytest.fixture
def org():
    return make_org("uoft")


@pytest.fixture
def me(org):
    return make_member(org, "me", role="both")


def key(member):
    return {"authorization": f"Token {Token.objects.get_or_create(user=member.user)[0].key}"}


def add(member, weekday=0):
    return ClassBlock.objects.create(
        profile=member,
        course_code="SECRET",
        weekday=weekday,
        start_time=time(9),
        end_time=time(12),
        campus=member.campus,
    )


def class_url(block):
    return reverse("api:timetable-detail", args=[block.pk])


@pytest.mark.django_db
def test_key_needed(client, me):
    for url in (ME, CLASSES, MATCHES):
        assert client.get(url).status_code == 401
        assert client.get(url, headers={"authorization": "Token wrong"}).status_code == 401
    data = client.get(ME, headers=key(me)).json()
    assert data["email"] == "me@uoft.ca" and data["postal_area"] == "M1C"
    assert "home_postal_code" not in data


@pytest.mark.django_db
def test_account_without_profile(client, django_user_model):
    client.force_login(django_user_model.objects.create_user("staff"))
    assert client.get(ME).status_code == 403


@pytest.mark.django_db
def test_timetable_create_change_delete(client, me):
    headers = key(me)
    body = {"course_code": "csci  1", "weekday": 1, "start_time": "09:00", "end_time": "10:00"}

    def send(method, url, data):
        return getattr(client, method)(url, data, content_type="application/json", headers=headers)

    response = send("post", CLASSES, body)
    assert response.status_code == 201
    block = ClassBlock.objects.get()
    assert (block.profile, block.course_code, block.campus) == (me, "CSCI 1", me.campus)
    overlap = send("post", CLASSES, {**body, "start_time": "09:30", "end_time": "11:00"})
    assert overlap.status_code == 400 and "overlaps" in overlap.json()["start_time"][0]
    assert send("post", CLASSES, {**body, "end_time": "08:00"}).status_code == 400
    assert send("patch", class_url(block), {"end_time": "10:30"}).status_code == 200
    block.refresh_from_db()
    assert block.end_time == time(10, 30)
    assert client.delete(class_url(block), headers=headers).status_code == 204
    assert not ClassBlock.objects.exists()


@pytest.mark.django_db
def test_other_peoples_classes_and_campuses_are_off_limits(client, org, me):
    theirs, mine = add(make_member(org, "other")), add(me)
    headers = key(me)
    assert [c["id"] for c in client.get(CLASSES, headers=headers).json()] == [mine.pk]
    assert client.get(class_url(theirs), headers=headers).status_code == 404
    assert client.delete(class_url(theirs), headers=headers).status_code == 404
    campus = make_org("yorku").campuses.get()
    response = client.patch(
        class_url(mine), {"campus": campus.pk}, content_type="application/json", headers=headers
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_matches(client, org, me):
    mate = make_member(org, "mate", role="driver")
    stranger = make_member(make_org("yorku"), "stranger", role="driver")
    for member in (me, mate, stranger):
        add(member)
    headers = key(me)
    response = client.get(MATCHES, headers=headers)
    (match,) = response.json()
    assert match["first_name"] == "Mate" and match["score"] == 12 and match["shared_days"] == [0]
    text = response.content.decode()
    assert "mate@" not in text and "1A4" not in text and "SECRET" not in text
    assert client.get(MATCHES, {"day": 2}, headers=headers).json() == []
    detail = client.get(reverse("api:match", args=[mate.pk]), headers=headers)
    assert detail.json() == match
    assert client.get(reverse("api:match", args=[stranger.pk]), headers=headers).status_code == 404


@pytest.mark.django_db
def test_matches_need_confirmed_email(client, org):
    new = make_member(org, "new", verified=False)
    response = client.get(MATCHES, headers=key(new))
    assert response.status_code == 403 and "Confirm" in response.json()["detail"]


@pytest.mark.django_db
def test_docs_page_and_keys(client, me):
    url = reverse("api:docs")
    assert "Log in" in client.get(url).content.decode()
    client.force_login(me.user)
    assert "api-key" not in client.get(url).content.decode()
    assert client.get(reverse("api:new_key")).status_code == 405
    client.post(reverse("api:new_key"))
    first = Token.objects.get().key
    assert first in client.get(url).content.decode()
    client.post(reverse("api:new_key"))
    assert Token.objects.get().key != first
    client.post(reverse("api:delete_key"))
    assert not Token.objects.exists()


@pytest.mark.django_db
def test_new_password_ends_key(me):
    key(me)
    form = StyledSetPasswordForm(
        me.user, {"new_password1": "fresh-pass-998", "new_password2": "fresh-pass-998"}
    )
    assert form.is_valid()
    form.save()
    assert not Token.objects.exists()


@pytest.mark.django_db
def test_rate_limit(client, me):
    headers = key(me)
    codes = [client.get(ME, headers=headers).status_code for _ in range(61)]
    assert codes[:60] == [200] * 60 and codes[60] == 429
