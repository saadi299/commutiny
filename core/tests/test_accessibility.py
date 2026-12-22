"""Basic accessibility rules checked on every main page."""

from html.parser import HTMLParser

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from carpools.models import Carpool, CarpoolMember

PUBLIC = ["core:home", "core:about", "organizations:list", "organizations:request", "api:docs"]
ANONYMOUS = ["accounts:login", "accounts:signup", "accounts:password_reset"]
MEMBER = [
    "accounts:profile",
    "accounts:profile_edit",
    "accounts:delete_account",
    "timetables:timetable",
    "timetables:add",
    "timetables:import",
    "matching:list",
    "matching:changes",
    "matching:preferences",
    "carpools:list",
    "carpools:inbox",
    "safety:blocked",
    "dashboard:overview",
    "dashboard:members",
    "dashboard:campuses",
    "dashboard:campus_add",
    "dashboard:reports",
]


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.headings, self.ids, self.labels, self.fields = 0, [], set(), []
        self.inside_label = 0
        self.has_main = self.has_language = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.headings += tag == "h1"
        self.has_language |= tag == "html" and bool(a.get("lang"))
        self.has_main |= tag == "main" and a.get("id") == "main"
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "label":
            self.inside_label += 1
            self.labels.add(a.get("for"))
        if tag in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit"):
            self.fields.append((a, self.inside_label > 0))

    def handle_endtag(self, tag):
        self.inside_label -= tag == "label"


def check(client, name):
    response = client.get(reverse(name))
    assert response.status_code == 200, name
    page = Page(response.content.decode())
    assert page.headings == 1, "exactly one main heading"
    assert page.has_main and page.has_language
    assert len(page.ids) == len(set(page.ids)), "ids must be unique"
    for attrs, wrapped in page.fields:
        named = wrapped or attrs.get("id") in page.labels or attrs.get("aria-label")
        assert named, f"no label for {attrs}"
        for described_by in (attrs.get("aria-describedby") or "").split():
            assert described_by in page.ids


@pytest.mark.django_db
@pytest.mark.parametrize("name", PUBLIC + ANONYMOUS)
def test_public_pages(client, name):
    check(client, name)


@pytest.mark.django_db
@pytest.mark.parametrize("name", PUBLIC + MEMBER)
def test_member_pages(client, name):
    org = make_org("uoft")
    org.allow_cross_org = True
    org.save()
    place = {"home_lat": "43.7", "home_lng": "-79.4"}
    me = make_member(org, "me", role="both", is_org_admin=True, **place)
    mate = make_member(org, "mate", **place)
    carpool = Carpool.objects.create(driver=me, campus=me.campus)
    CarpoolMember.objects.create(carpool=carpool, profile=mate)
    client.force_login(me.user)
    check(client, name)


@pytest.mark.django_db
def test_errors_are_linked_to_their_field(client):
    html = client.post(reverse("accounts:signup"), {"first_name": "A"}).content.decode()
    assert 'aria-invalid="true"' in html
    assert 'id="id_email_error"' in html


@pytest.mark.django_db
def test_current_page_is_marked(client):
    html = client.get(reverse("core:about")).content.decode()
    assert f'href="{reverse("core:about")}" aria-current="page"' in html
    assert html.count("aria-current=") == 1
