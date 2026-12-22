import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command


@pytest.fixture
def admin_env(monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "first-long-password")


@pytest.mark.django_db
def test_creates_admin_from_environment(admin_env):
    call_command("ensure_admin")
    user = get_user_model().objects.get(username="admin")
    assert user.is_superuser and user.is_staff
    assert user.check_password("first-long-password")


@pytest.mark.django_db
def test_never_changes_an_existing_account(admin_env, monkeypatch):
    call_command("ensure_admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "second-long-password")
    call_command("ensure_admin")
    user = get_user_model().objects.get(username="admin")
    assert user.check_password("first-long-password")


@pytest.mark.django_db
def test_does_nothing_without_variables(monkeypatch):
    monkeypatch.delenv("ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    call_command("ensure_admin")
    assert not get_user_model().objects.exists()
