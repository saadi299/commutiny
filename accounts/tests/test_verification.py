import pytest
from django.core import mail, signing
from django.urls import reverse

from accounts.models import MemberProfile
from accounts.tests.factories import make_member, make_org
from accounts.verification import SALT, make_token


@pytest.mark.django_db
def test_signup_sends_verification_email(client):
    make_org("uoft")
    client.post(
        reverse("accounts:signup"),
        {
            "first_name": "Ana",
            "email": "ana@uoft.ca",
            "password1": "carpool-rides-2026",
            "password2": "carpool-rides-2026",
        },
    )
    assert len(mail.outbox) == 1
    assert "/accounts/verify/" in mail.outbox[0].body
    assert mail.outbox[0].to == ["ana@uoft.ca"]


@pytest.mark.django_db
def test_valid_link_verifies(client):
    member = make_member(make_org(), verified=False)
    client.get(reverse("accounts:verify", args=[make_token(member)]))
    member.refresh_from_db()
    assert member.is_verified


@pytest.mark.django_db
def test_tampered_link_fails(client):
    member = make_member(make_org(), verified=False)
    token = make_token(member)[:-2] + "xx"
    client.get(reverse("accounts:verify", args=[token]))
    member.refresh_from_db()
    assert not member.is_verified


@pytest.mark.django_db
def test_expired_link_fails(client, monkeypatch):
    member = make_member(make_org(), verified=False)
    token = make_token(member)
    original = signing.loads

    def expired(value, **kwargs):
        if kwargs.get("salt") == SALT:
            raise signing.SignatureExpired("expired")
        return original(value, **kwargs)

    monkeypatch.setattr("accounts.verification.signing.loads", expired)
    client.get(reverse("accounts:verify", args=[token]))
    member.refresh_from_db()
    assert not member.is_verified


@pytest.mark.django_db
def test_banner_and_resend(client):
    member = make_member(make_org(), verified=False)
    client.force_login(member.user)
    html = client.get(reverse("core:home")).content.decode()
    assert 'data-testid="verify-banner"' in html
    client.post(reverse("accounts:verify_resend"))
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_verified_member_sees_no_banner(client):
    member = make_member(make_org(), verified=True)
    client.force_login(member.user)
    assert b"verify-banner" not in client.get(reverse("core:home")).content
    assert MemberProfile.objects.filter(is_verified=True).count() == 1


@pytest.mark.django_db
def test_link_fails_after_email_change(client):
    member = make_member(make_org(), verified=False)
    token = make_token(member)
    member.user.email = "new-address@uoft.ca"
    member.user.save(update_fields=["email"])
    response = client.get(reverse("accounts:verify", args=[token]), follow=True)
    member.refresh_from_db()
    assert not member.is_verified
    assert b"invalid or has expired" in response.content


@pytest.mark.django_db
def test_link_fails_after_profile_deleted(client):
    member = make_member(make_org(), verified=False)
    token = make_token(member)
    member.delete()
    response = client.get(reverse("accounts:verify", args=[token]), follow=True)
    assert b"invalid or has expired" in response.content
    assert not MemberProfile.objects.filter(is_verified=True).exists()
