import pytest
from django.urls import reverse

from accounts.forms import ProfileForm
from accounts.interests import hobby_list, normalize_hobbies
from accounts.tests.factories import make_member, make_org


def test_hobby_list_trims_dedupes_and_capitalizes():
    assert hobby_list(" hiking,Chess ,, hiking , k-pop  dance") == [
        "Hiking",
        "Chess",
        "K-pop dance",
    ]
    assert normalize_hobbies("jazz,  JAZZ, coffee") == "Jazz, Coffee"
    assert hobby_list("") == []


def form_data(member, **extra):
    data = {
        "campus": member.campus_id,
        "role": member.role,
        "home_postal_code": "M1C 1A4",
        "phone": "",
        "program": "",
        "department": "",
        "hobbies": "",
    }
    data.update(extra)
    return data


@pytest.mark.django_db
def test_profile_form_saves_clean_interests():
    member = make_member(make_org("otu"), "ana")
    form = ProfileForm(
        form_data(member, program=" Software   Engineering ", hobbies="chess, hiking,chess"),
        instance=member,
    )
    assert form.is_valid(), form.errors
    saved = form.save()
    assert saved.program == "Software Engineering"
    assert saved.hobbies == "Chess, Hiking"
    assert saved.hobby_list == ["Chess", "Hiking"]


@pytest.mark.django_db
def test_too_many_or_too_long_hobbies_are_refused():
    member = make_member(make_org("otu"), "ana")
    many = ", ".join(f"hobby {i}" for i in range(9))
    assert "hobbies" in ProfileForm(form_data(member, hobbies=many), instance=member).errors
    long = "x" * 31
    assert "hobbies" in ProfileForm(form_data(member, hobbies=long), instance=member).errors


@pytest.mark.django_db
def test_profile_page_shows_interests(client):
    member = make_member(make_org("otu"), "ana", program="Nursing", hobbies="Chess, Jazz")
    client.force_login(member.user)
    html = client.get(reverse("accounts:profile")).content.decode()
    assert 'data-testid="interests"' in html
    assert "Nursing" in html and ">Chess<" in html and ">Jazz<" in html


@pytest.mark.django_db
def test_demo_members_get_interests(settings):
    from django.core.management import call_command

    from accounts.models import MemberProfile

    settings.DEBUG = True
    call_command("seed")
    demo = MemberProfile.objects.filter(user__username__startswith="demo.student")
    assert not demo.filter(program="").exists()
    assert all(2 <= len(m.hobby_list) <= 4 for m in demo[:50])
