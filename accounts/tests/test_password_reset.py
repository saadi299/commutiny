import re

import pytest
from django.core import mail
from django.urls import reverse

from accounts.tests.factories import make_member, make_org

NEW_PASSWORD = "brand-new-pass-4821"  # noqa: S105


def _reset_link(message) -> str:
    match = re.search(r"https?://[^/\s]+(/accounts/password-reset/[^\s]+/)", message.body)
    assert match, message.body
    return match.group(1)


@pytest.mark.django_db
def test_login_page_links_to_password_reset(client):
    html = client.get(reverse("accounts:login")).content.decode()
    assert f'href="{reverse("accounts:password_reset")}"' in html
    assert "Forgot your password?" in html


@pytest.mark.django_db
def test_reset_request_sends_email_any_case(client):
    make_member(make_org("uoft"), username="sam")
    response = client.post(reverse("accounts:password_reset"), {"email": "SAM@UofT.ca"})
    assert response.status_code == 302
    assert response.url == reverse("accounts:password_reset_done")
    assert len(mail.outbox) == 1
    message = mail.outbox[0]
    assert message.to == ["sam@uoft.ca"]
    assert message.subject == "Reset your Commutiny password"
    assert "Hi Sam" in message.body
    assert "/accounts/password-reset/" in message.body


@pytest.mark.django_db
def test_unknown_email_sends_nothing_but_looks_the_same(client):
    response = client.post(reverse("accounts:password_reset"), {"email": "ghost@uoft.ca"})
    assert response.status_code == 302
    assert response.url == reverse("accounts:password_reset_done")
    assert mail.outbox == []


@pytest.mark.django_db
def test_full_reset_flow_changes_password(client):
    member = make_member(make_org("uoft"), username="sam")
    client.post(reverse("accounts:password_reset"), {"email": "sam@uoft.ca"})
    link = _reset_link(mail.outbox[0])

    # Django swaps the token into the session and redirects to a set-password URL.
    response = client.get(link, follow=True)
    assert b"Choose a new password" in response.content
    set_password_url = response.redirect_chain[-1][0]

    response = client.post(
        set_password_url, {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD}
    )
    assert response.status_code == 302
    assert response.url == reverse("accounts:password_reset_complete")
    member.user.refresh_from_db()
    assert member.user.check_password(NEW_PASSWORD)

    response = client.post(
        reverse("accounts:login"), {"username": "sam@uoft.ca", "password": NEW_PASSWORD}
    )
    assert response.status_code == 302


@pytest.mark.django_db
def test_link_works_only_once(client):
    make_member(make_org("uoft"), username="sam")
    client.post(reverse("accounts:password_reset"), {"email": "sam@uoft.ca"})
    link = _reset_link(mail.outbox[0])
    response = client.get(link, follow=True)
    client.post(
        response.redirect_chain[-1][0],
        {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD},
    )
    response = client.get(link, follow=True)
    assert b"This link no longer works" in response.content


@pytest.mark.django_db
def test_tampered_link_is_rejected(client):
    member = make_member(make_org("uoft"), username="sam")
    url = reverse("accounts:password_reset_confirm", kwargs={"uidb64": "MQ", "token": "bad-token"})
    response = client.get(url, follow=True)
    assert b"This link no longer works" in response.content
    member.user.refresh_from_db()
    assert member.user.check_password("pass-12345-word")


@pytest.mark.django_db
def test_weak_or_mismatched_new_password_is_refused(client):
    member = make_member(make_org("uoft"), username="sam")
    client.post(reverse("accounts:password_reset"), {"email": "sam@uoft.ca"})
    response = client.get(_reset_link(mail.outbox[0]), follow=True)
    set_password_url = response.redirect_chain[-1][0]

    response = client.post(set_password_url, {"new_password1": "123", "new_password2": "123"})
    assert response.status_code == 200
    response = client.post(
        set_password_url, {"new_password1": NEW_PASSWORD, "new_password2": "different-pass-99"}
    )
    assert response.status_code == 200
    member.user.refresh_from_db()
    assert member.user.check_password("pass-12345-word")
