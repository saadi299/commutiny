from datetime import time

import pytest
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from dashboard.views import campus_bars
from organizations.models import Campus
from safety.models import Report
from timetables.models import ClassBlock

PAGES = ["overview", "members", "campuses", "campus_add", "reports"]


@pytest.fixture
def org():
    return make_org("uoft", campuses=2)


@pytest.fixture
def boss(org):
    return make_member(org, "boss", is_org_admin=True)


@pytest.mark.django_db
@pytest.mark.parametrize("page", PAGES)
def test_only_verified_admins(client, org, boss, page):
    url = reverse(f"dashboard:{page}")
    assert client.get(url).status_code == 302
    client.force_login(make_member(org, "plain").user)
    assert client.get(url).status_code == 404
    client.force_login(make_member(org, "new", is_org_admin=True, verified=False).user)
    assert client.get(url).status_code == 404
    client.force_login(boss.user)
    assert client.get(url).status_code == 200


@pytest.mark.django_db
def test_nav_link_only_for_admins(client, org, boss):
    link = f'href="{reverse("dashboard:overview")}"'
    client.force_login(boss.user)
    assert link in client.get("/").content.decode()
    client.force_login(make_member(org, "plain").user)
    assert link not in client.get("/").content.decode()


@pytest.mark.django_db
def test_overview_counts_own_organization_only(client, org, boss):
    moved = make_member(org, "moved", verified=False)
    moved.campus = org.campuses.last()
    moved.save()
    make_member(make_org("yorku"), "stranger")
    client.force_login(boss.user)
    stats = dict(client.get(reverse("dashboard:overview")).context["stats"])
    assert stats["Members"] == 2 and stats["Confirmed email"] == 1
    make_member(org, "third")
    assert [(r["count"], r["percent"]) for r in campus_bars(org)] == [(2, 100), (1, 50)]


@pytest.mark.django_db
def test_member_list_search_and_privacy(client, org, boss):
    make_member(org, "alice"), make_member(org, "bob")
    make_member(make_org("yorku"), "alicia")
    client.force_login(boss.user)
    html = client.get(reverse("dashboard:members"), {"q": "ali"}).content.decode()
    assert "alice@uoft.ca" in html
    assert "bob@uoft.ca" not in html and "alicia" not in html
    assert "M1C" not in html


CAMPUS = {
    "name": "North",
    "address": "2 Road",
    "postal_code": "m1c 1a4",
    "lat": "43.78",
    "lng": "-79.18",
}


@pytest.mark.django_db
def test_add_and_edit_campus(client, org, boss):
    client.force_login(boss.user)
    add = reverse("dashboard:campus_add")
    assert client.post(add, CAMPUS).status_code == 302
    north = Campus.objects.get(name="North")
    assert north.organization == org and north.postal_code == "M1C 1A4"
    assert b"already have a campus" in client.post(add, {**CAMPUS, "name": "north"}).content
    assert client.post(add, {**CAMPUS, "name": "Far", "lat": "10"}).status_code == 200
    client.post(reverse("dashboard:campus_edit", args=[north.pk]), {**CAMPUS, "name": "Northern"})
    north.refresh_from_db()
    assert north.name == "Northern"


@pytest.mark.django_db
def test_campus_of_other_organization_is_off_limits(client, boss):
    theirs = make_org("yorku").campuses.get()
    client.force_login(boss.user)
    for name in ("campus_edit", "campus_delete"):
        assert (
            client.post(reverse(f"dashboard:{name}", args=[theirs.pk]), CAMPUS).status_code == 404
        )
    assert Campus.objects.filter(pk=theirs.pk, name="Campus 0").exists()


@pytest.mark.django_db
def test_only_unused_campus_can_be_deleted(client, org, boss):
    used, spare = org.campuses.order_by("name")
    block = ClassBlock.objects.create(
        profile=boss,
        course_code="C",
        weekday=0,
        start_time=time(9),
        end_time=time(10),
        campus=spare,
    )
    client.force_login(boss.user)
    for campus in (used, spare):
        client.post(reverse("dashboard:campus_delete", args=[campus.pk]))
    assert org.campuses.count() == 2
    block.delete()
    client.post(reverse("dashboard:campus_delete", args=[spare.pk]))
    assert list(org.campuses.all()) == [used]


@pytest.mark.django_db
def test_reports(client, org, boss):
    rider, driver = make_member(org, "rio"), make_member(org, "dana")
    theirs = make_member(make_org("yorku"), "stranger")
    mine = Report.objects.create(reporter=rider, reported=driver, reason="unsafe", details="Fast")
    about_boss = Report.objects.create(reporter=rider, reported=boss, reason="other")
    elsewhere = Report.objects.create(reported=theirs, reason="other")
    client.force_login(boss.user)
    page = client.get(reverse("dashboard:reports"))
    assert [r.pk for r in page.context["page"]] == [mine.pk]
    assert "1 report waiting" in client.get(reverse("dashboard:overview")).content.decode()
    for report in (about_boss, elsewhere):
        url = reverse("dashboard:report_review", args=[report.pk])
        assert client.post(url).status_code == 404
    client.post(reverse("dashboard:report_review", args=[mine.pk]))
    mine.refresh_from_db()
    assert mine.status == "reviewed" and mine.reviewed_at


@pytest.mark.django_db
def test_toggle_cross_org(client, org, boss):
    url = reverse("dashboard:cross_org")
    client.force_login(boss.user)

    # Initial state is True (or default)
    org.allow_cross_org = False
    org.save()

    # Toggle on
    response = client.post(url, {"allow_cross_org": "1"}, follow=True)
    assert response.status_code == 200
    org.refresh_from_db()
    assert org.allow_cross_org is True

    # Toggle off
    response = client.post(url, {}, follow=True)
    assert response.status_code == 200
    org.refresh_from_db()
    assert org.allow_cross_org is False
