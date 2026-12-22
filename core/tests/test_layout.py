import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org


@pytest.mark.django_db
def test_layout_loads_design_system_and_theme(client):
    html = client.get(reverse("core:home")).content.decode()
    assert "css/app.css" in html
    assert "js/tailwind.config.js" in html
    assert 'class="site-header"' in html


@pytest.mark.django_db
def test_visitors_get_no_app_tab_bar(client):
    html = client.get(reverse("core:home")).content.decode()
    assert 'class="tabbar' not in html


@pytest.mark.django_db
def test_members_get_tab_bar_with_current_section(client):
    org = make_org("otu", "Ontario Tech")
    member = make_member(org, "ana")
    client.force_login(member.user)
    html = client.get(reverse("matching:list")).content.decode()
    tabbar = html[html.index('class="tabbar') :]
    assert reverse("carpools:inbox") in tabbar
    assert 'href="/matches/" aria-current="page"' in tabbar


def test_theme_defines_ontario_tech_colours():
    from pathlib import Path

    from django.conf import settings

    theme = (Path(settings.BASE_DIR) / "static/js/tailwind.config.js").read_text()
    assert '800: "#003c71"' in theme
    assert '500: "#0077ca"' in theme
