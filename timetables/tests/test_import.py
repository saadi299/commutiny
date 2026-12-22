from datetime import time

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from accounts.tests.factories import make_member, make_org
from timetables.csv_import import ImportProblem, import_timetable
from timetables.models import ClassBlock

GOOD = b"""course,day,start,end,campus
csci  2000,Monday,09:40,11:00,
MATH 1010,wed,2:10 PM,3:30pm,Campus 1
"""


@pytest.fixture
def me():
    return make_member(make_org("uoft", campuses=2), "me")


def upload(client, data):
    return client.post(
        reverse("timetables:import"), {"file": SimpleUploadedFile("t.csv", data)}, follow=True
    )


@pytest.mark.django_db
def test_import_adds_classes(client, me):
    client.force_login(me.user)
    assert b"Imported 2 class(es)." in upload(client, GOOD).content
    first, second = ClassBlock.objects.order_by("weekday")
    assert (first.profile, first.course_code, first.weekday) == (me, "CSCI 2000", 0)
    assert first.campus == me.campus
    assert (second.weekday, second.start_time, second.end_time) == (2, time(14, 10), time(15, 30))
    assert second.campus.name == "Campus 1"


@pytest.mark.django_db
def test_importing_twice_adds_nothing(me):
    assert import_timetable(me, GOOD) == (2, 0)
    assert import_timetable(me, b"\xef\xbb\xbf" + GOOD) == (0, 2)  # Excel adds this marker
    assert ClassBlock.objects.count() == 2


@pytest.mark.django_db
def test_one_bad_row_imports_nothing(client, me):
    client.force_login(me.user)
    data = (
        GOOD
        + b"A 1,Funday,09:00,10:00,\nA 2,Fri,nine,10:00,\nA 3,Mon,10:00,12:00,\n,Tue,9:00,10:00,\n"
    )
    html = upload(client, data).content.decode()
    assert "Class 3: &quot;Funday&quot; is not a day" in html
    assert "Class 4: &quot;nine&quot; is not a time" in html
    assert "Class 5: This overlaps with CSCI 2000" in html
    assert "Class 6: the course is missing" in html
    assert not ClassBlock.objects.exists()


@pytest.mark.django_db
def test_campus_of_another_organization_refused(me):
    other = make_org("yorku")
    other.campuses.update(name="Keele")
    with pytest.raises(ImportProblem, match="own organization"):
        import_timetable(me, b"course,day,start,end,campus\nA,Mon,09:00,10:00,Keele\n")


@pytest.mark.django_db
@pytest.mark.parametrize(
    "data,problem",
    [
        (b"PK\x03\x04\xff\xfe", "not a CSV"),
        (b"course,day\nA,Mon\n", "start, end"),
        (b"course,day,start,end\n", "no classes"),
        (b"course,day,start,end\n" + b"A,Mon,09:00,10:00\n" * 101, "more than 100"),
    ],
)
def test_unusable_files(me, data, problem):
    with pytest.raises(ImportProblem, match=problem):
        import_timetable(me, data)


@pytest.mark.django_db
def test_large_file_and_login(client, me):
    assert client.get(reverse("timetables:import")).status_code == 302
    client.force_login(me.user)
    assert b"too large" in upload(client, b"x" * 100_001).content
