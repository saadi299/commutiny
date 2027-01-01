import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import MemberProfile
from accounts.tests.factories import make_member, make_org

URL = "accounts:signup"
GOOD = {"first_name": "Priya", "password1": "carpool-rides-2026", "password2": "carpool-rides-2026"}


@pytest.mark.django_db
def test_signup_joins_organization_by_domain(client):
    org = make_org("uoft", campuses=2)
    response = client.post(reverse(URL), {**GOOD, "email": "Priya@UofT.ca"})
    assert response.status_code == 302
    assert response.url == reverse("accounts:profile")
    profile = MemberProfile.objects.get(user__username="priya@uoft.ca")
    assert profile.organization == org
    assert profile.campus.organization == org
    assert profile.user.first_name == "Priya"
    assert client.get(reverse("core:home")).wsgi_request.user.is_authenticated


@pytest.mark.django_db
def test_unsupported_domain_rejected(client):
    make_org("uoft")
    response = client.post(reverse(URL), {**GOOD, "email": "x@gmail.com"})
    assert response.status_code == 200
    assert b"not supported yet" in response.content
    assert reverse("organizations:list").encode() in response.content
    assert not get_user_model().objects.exists()


@pytest.mark.django_db
def test_duplicate_email_rejected(client):
    org = make_org("uoft")
    make_member(org, username="priya")
    response = client.post(reverse(URL), {**GOOD, "email": "priya@uoft.ca"})
    assert b"already exists" in response.content
    assert MemberProfile.objects.count() == 1


@pytest.mark.django_db
def test_password_mismatch_and_weak_password(client):
    make_org("uoft")
    r1 = client.post(reverse(URL), {**GOOD, "email": "a@uoft.ca", "password2": "other-pass-2026"})
    assert b"do not match" in r1.content
    r2 = client.post(
        reverse(URL), {**GOOD, "email": "a@uoft.ca", "password1": "123", "password2": "123"}
    )
    assert r2.status_code == 200
    assert not MemberProfile.objects.exists()


@pytest.mark.django_db
def test_signup_link_shown_to_visitors(client):
    html = client.get(reverse("core:home")).content.decode()
    assert f'href="{reverse(URL)}"' in html


@pytest.mark.django_db
def test_signup_prefills_email_from_home_page(client):
    html = client.get(reverse("accounts:signup") + "?email=ana@otu.ca").content.decode()
    assert 'value="ana@otu.ca"' in html


@pytest.mark.django_db
def test_signed_in_member_is_sent_home(client):
    member = make_member(make_org("uoft"))
    client.force_login(member.user)
    response = client.get(reverse(URL))
    assert response.status_code == 302
    assert response.url == reverse("core:home")
    response = client.post(reverse(URL), {**GOOD, "email": "second@uoft.ca"})
    assert response.url == reverse("core:home")
    assert not get_user_model().objects.filter(username="second@uoft.ca").exists()
