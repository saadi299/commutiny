import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import MemberProfile
from accounts.tests.factories import make_member, make_org
from carpools.models import Carpool, CarpoolMember, CarpoolRequest
from timetables.models import ClassBlock

URL = "accounts:delete_account"
PASSWORD = "pass-12345-word"  # noqa: S105


@pytest.fixture
def org():
    return make_org("uoft")


@pytest.mark.django_db
def test_login_required(client):
    response = client.get(reverse(URL))
    assert response.status_code == 302
    assert reverse("accounts:login") in response["Location"]


@pytest.mark.django_db
def test_profile_links_to_delete_page(client, org):
    member = make_member(org)
    client.force_login(member.user)
    page = client.get(reverse("accounts:profile")).content.decode()
    assert reverse(URL) in page


@pytest.mark.django_db
def test_confirmation_page_explains_what_is_deleted(client, org):
    member = make_member(org)
    client.force_login(member.user)
    response = client.get(reverse(URL))
    assert response.status_code == 200
    page = response.content.decode()
    assert "cannot be undone" in page
    assert member.user.email in page


@pytest.mark.django_db
def test_get_does_not_delete(client, org):
    member = make_member(org)
    client.force_login(member.user)
    client.get(reverse(URL))
    assert MemberProfile.objects.filter(pk=member.pk).exists()


@pytest.mark.django_db
def test_wrong_password_keeps_account(client, org):
    member = make_member(org)
    client.force_login(member.user)
    response = client.post(reverse(URL), {"password": "not-my-password"})
    assert response.status_code == 200
    assert "That password is not correct." in response.content.decode()
    assert get_user_model().objects.filter(pk=member.user.pk).exists()
    assert MemberProfile.objects.filter(pk=member.pk).exists()


@pytest.mark.django_db
def test_empty_password_keeps_account(client, org):
    member = make_member(org)
    client.force_login(member.user)
    response = client.post(reverse(URL), {"password": ""})
    assert response.status_code == 200
    assert MemberProfile.objects.filter(pk=member.pk).exists()


@pytest.mark.django_db
def test_correct_password_deletes_and_logs_out(client, org):
    member = make_member(org)
    user_pk = member.user.pk
    client.force_login(member.user)
    response = client.post(reverse(URL), {"password": PASSWORD}, follow=True)
    assert response.redirect_chain[-1][0] == reverse("core:home")
    assert "Your account and all your data were deleted." in response.content.decode()
    assert not get_user_model().objects.filter(pk=user_pk).exists()
    assert not MemberProfile.objects.filter(pk=member.pk).exists()
    assert "_auth_user_id" not in client.session
    assert client.get(reverse("accounts:profile")).status_code == 302


@pytest.mark.django_db
def test_deletes_linked_data(client, org):
    member = make_member(org, "me", role="driver")
    other = make_member(org, "pal", role="rider")
    rider = make_member(org, "rid", role="rider")
    ClassBlock.objects.create(
        profile=member,
        campus=member.campus,
        course_code="CS101",
        weekday=0,
        start_time="09:00",
        end_time="10:00",
    )
    CarpoolRequest.objects.create(sender=member, receiver=other)
    CarpoolRequest.objects.create(sender=rider, receiver=member)
    driven = Carpool.objects.create(campus=member.campus, driver=member)
    CarpoolMember.objects.create(carpool=driven, profile=rider)
    others_carpool = Carpool.objects.create(campus=other.campus, driver=other)
    CarpoolMember.objects.create(carpool=others_carpool, profile=member)

    client.force_login(member.user)
    client.post(reverse(URL), {"password": PASSWORD})

    assert not ClassBlock.objects.filter(profile_id=member.pk).exists()
    assert not CarpoolRequest.objects.exists()
    assert not Carpool.objects.filter(pk=driven.pk).exists()
    assert Carpool.objects.filter(pk=others_carpool.pk).exists()
    assert not CarpoolMember.objects.filter(profile_id=member.pk).exists()
    assert set(MemberProfile.objects.values_list("pk", flat=True)) == {other.pk, rider.pk}


@pytest.mark.django_db
def test_only_own_account_is_deleted(client, org):
    member = make_member(org, "me")
    neighbour = make_member(org, "next")
    outsider = make_member(make_org("yorku"), "far")
    client.force_login(member.user)
    client.post(reverse(URL), {"password": PASSWORD})
    assert set(MemberProfile.objects.values_list("pk", flat=True)) == {neighbour.pk, outsider.pk}
    assert org.members.count() == 1
