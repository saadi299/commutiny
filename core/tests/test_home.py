import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_home_page_loads(client):
    response = client.get(reverse("core:home"))
    assert response.status_code == 200
    assert b"Share the ride to campus" in response.content


@pytest.mark.django_db
def test_home_page_shows_three_steps(client):
    response = client.get(reverse("core:home"))
    assert len(response.context["steps"]) == 3


@pytest.mark.django_db
def test_home_page_has_about_nav_link(client):
    response = client.get(reverse("core:home"))
    assert response.status_code == 200
    about_url = reverse("core:about")
    assert f'href="{about_url}"'.encode() in response.content


@pytest.mark.django_db
def test_home_page_includes_mobile_nav_elements(client):
    response = client.get(reverse("core:home"))
    assert response.status_code == 200
    assert b'id="mobile-menu-button"' in response.content
    assert b'aria-controls="mobile-menu"' in response.content
    assert b'aria-expanded="false"' in response.content
    assert b'src="/static/js/nav.js"' in response.content or b"js/nav.js" in response.content


@pytest.mark.django_db
def test_about_page_loads(client):
    response = client.get(reverse("core:about"))
    assert response.status_code == 200
    assert b"Privacy" in response.content or b"privacy" in response.content
    assert b"postal code" in response.content.lower()


@pytest.mark.django_db
def test_about_view_renders_correct_template(client):
    response = client.get(reverse("core:about"))
    assert response.status_code == 200
    template_names = [t.name for t in response.templates]
    assert "core/about.html" in template_names


def test_health_endpoint(client):
    response = client.get(reverse("core:health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_home_hero_has_email_form_for_visitors(client):
    html = client.get(reverse("core:home")).content.decode()
    assert 'data-testid="hero-form"' in html
    assert f'action="{reverse("accounts:signup")}"' in html


@pytest.mark.django_db
def test_home_shows_real_organization_counts(client):
    from accounts.tests.factories import make_org

    make_org("otu", "Ontario Tech", campuses=2)
    make_org("uoft", "University of Toronto", campuses=1)
    response = client.get(reverse("core:home"))
    assert response.context["organization_count"] == 2
    assert response.context["campus_count"] == 3
    assert "Ontario Tech" in response.content.decode()


@pytest.mark.django_db
def test_home_shows_feature_grid(client):
    response = client.get(reverse("core:home"))
    assert len(response.context["features"]) == 6


@pytest.mark.django_db
def test_members_see_their_matches_button_instead_of_the_form(client):
    from accounts.tests.factories import make_member, make_org

    member = make_member(make_org("otu"), "ana")
    client.force_login(member.user)
    html = client.get(reverse("core:home")).content.decode()
    assert 'data-testid="hero-form"' not in html
    assert "See my matches" in html
