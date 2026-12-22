import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command

from organizations.models import Organization


@pytest.mark.django_db
def test_load_organizations_runs_with_debug_off(settings):
    """Production runs with DEBUG off, so the command must not refuse like seed does."""
    settings.DEBUG = False
    call_command("load_organizations")

    ontario_tech = Organization.objects.get(code="ontariotech")
    assert ontario_tech.email_domains.filter(domain="ontariotechu.net").exists()
    assert ontario_tech.campuses.count() == 2


@pytest.mark.django_db
def test_load_organizations_is_safe_to_repeat(settings):
    settings.DEBUG = False
    call_command("load_organizations")
    first_count = Organization.objects.count()
    call_command("load_organizations")

    assert first_count > 0
    assert Organization.objects.count() == first_count


@pytest.mark.django_db
def test_load_organizations_creates_no_demo_accounts(settings):
    settings.DEBUG = False
    call_command("load_organizations")

    assert not get_user_model().objects.exists()


@pytest.mark.django_db
def test_loaded_provinces_are_valid_codes():
    """YAML reads an unquoted ON as true, which Postgres rejects as too long."""
    call_command("load_organizations")
    codes = {code for code, _ in Organization.PROVINCE_CHOICES}
    assert set(Organization.objects.values_list("province", flat=True)) <= codes
