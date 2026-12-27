"""Edge cases of the organization loader, using a small YAML file in a temporary folder."""

from decimal import Decimal
from io import StringIO

import pytest

from organizations.loader import load_canadian_universities
from organizations.models import Campus, EmailDomain, Organization


def write_yaml(base_dir, text: str) -> None:
    data_dir = base_dir / "data"
    data_dir.mkdir()
    (data_dir / "canadian_universities.yaml").write_text(text, encoding="utf-8")


@pytest.mark.django_db
def test_missing_file_is_reported_and_loads_nothing(settings, tmp_path):
    settings.BASE_DIR = tmp_path
    out = StringIO()

    load_canadian_universities(out)

    assert "file not found" in out.getvalue()
    assert not Organization.objects.exists()


@pytest.mark.django_db
def test_domains_given_as_mappings_are_loaded(settings, tmp_path):
    settings.BASE_DIR = tmp_path
    write_yaml(
        tmp_path,
        """
organizations:
  - code: testu
    name: Test University
    province: "ON"
    domains:
      - domain: " Mail.TestU.ca "
      - plain.testu.ca
""",
    )

    load_canadian_universities(StringIO())

    org = Organization.objects.get(code="testu")
    assert set(org.email_domains.values_list("domain", flat=True)) == {
        "mail.testu.ca",
        "plain.testu.ca",
    }


@pytest.mark.django_db
def test_blank_domains_are_skipped(settings, tmp_path):
    settings.BASE_DIR = tmp_path
    write_yaml(
        tmp_path,
        """
organizations:
  - code: testu
    name: Test University
    province: "ON"
    email_domains: ["   ", testu.ca]
    campuses: []
""",
    )

    load_canadian_universities(StringIO())

    assert list(EmailDomain.objects.values_list("domain", flat=True)) == ["testu.ca"]


@pytest.mark.django_db
def test_campus_without_coordinates_gets_zero(settings, tmp_path):
    settings.BASE_DIR = tmp_path
    write_yaml(
        tmp_path,
        """
organizations:
  - code: testu
    name: Test University
    province: "ON"
    campuses:
      - name: Main
        postal_code: L1G 0C5
""",
    )

    load_canadian_universities(StringIO())

    campus = Campus.objects.get(organization__code="testu", name="Main")
    assert campus.lat == Decimal("0")
    assert campus.lng == Decimal("0")
    assert campus.address == ""
