"""Tests for configuration branches in config/settings.py."""

import importlib
import os
from unittest import mock

import pytest


def reload_settings():
    """Reload config.settings module to test configuration logic at import time."""
    import config.settings

    return importlib.reload(config.settings)


def test_production_mode_without_secret_key_raises_error():
    """When DJANGO_DEBUG is False and DJANGO_SECRET_KEY is unset, raise RuntimeError."""
    with (
        mock.patch.dict(os.environ, {"DJANGO_DEBUG": "False"}, clear=True),
        pytest.raises(
            RuntimeError, match="DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is off."
        ),
    ):
        reload_settings()


def test_production_mode_with_secret_key():
    """When DJANGO_DEBUG is False and DJANGO_SECRET_KEY is provided, settings load securely."""
    env = {
        "DJANGO_DEBUG": "False",
        "DJANGO_SECRET_KEY": "a-secure-production-secret-key",
        "DJANGO_ALLOWED_HOSTS": "example.com,app.example.ca",
    }
    with mock.patch.dict(os.environ, env, clear=True):
        settings_module = reload_settings()
        assert settings_module.DEBUG is False
        assert settings_module.SECRET_KEY == "a-secure-production-secret-key"
        assert "example.com" in settings_module.ALLOWED_HOSTS
        assert "app.example.ca" in settings_module.ALLOWED_HOSTS


def test_render_external_hostname_appended_to_allowed_hosts():
    """If RENDER_EXTERNAL_HOSTNAME is present in environment, append it to ALLOWED_HOSTS."""
    env = {
        "DJANGO_DEBUG": "True",
        "DJANGO_SECRET_KEY": "dev-secret-key",
        "DJANGO_ALLOWED_HOSTS": "localhost,127.0.0.1",
        "RENDER_EXTERNAL_HOSTNAME": "example-app.onrender.com",
    }
    with mock.patch.dict(os.environ, env, clear=True):
        settings_module = reload_settings()
        assert "example-app.onrender.com" in settings_module.ALLOWED_HOSTS


def test_custom_email_settings():
    """Test custom email configuration via DJANGO_EMAIL_* environment variables."""
    env = {
        "DJANGO_DEBUG": "True",
        "DJANGO_SECRET_KEY": "dev-secret-key",
        "DJANGO_EMAIL_BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "DJANGO_EMAIL_HOST": "smtp.sendgrid.net",
        "DJANGO_EMAIL_PORT": "587",
        "DJANGO_EMAIL_HOST_USER": "apikey",
        "DJANGO_EMAIL_HOST_PASSWORD": "secret-password",
        "DJANGO_EMAIL_USE_TLS": "True",
        "DJANGO_DEFAULT_FROM_EMAIL": "notifications@example.ca",
    }
    with mock.patch.dict(os.environ, env, clear=True):
        settings_module = reload_settings()
        assert settings_module.EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend"
        assert settings_module.EMAIL_HOST == "smtp.sendgrid.net"
        assert settings_module.EMAIL_PORT == 587
        assert settings_module.EMAIL_HOST_USER == "apikey"
        assert settings_module.EMAIL_HOST_PASSWORD == "secret-password"
        assert settings_module.EMAIL_USE_TLS is True
        assert settings_module.DEFAULT_FROM_EMAIL == "notifications@example.ca"


PRODUCTION_ENV = {
    "DJANGO_DEBUG": "False",
    "DJANGO_SECRET_KEY": "a-secure-production-secret-key",
    "DJANGO_ALLOWED_HOSTS": "example.com",
}


def test_hsts_preload_off_by_default_and_its_check_silenced():
    """Production leaves HSTS preload off and silences only the preload deploy check."""
    with mock.patch.dict(os.environ, PRODUCTION_ENV, clear=True):
        settings_module = reload_settings()
        assert settings_module.SECURE_HSTS_SECONDS > 0
        assert settings_module.SECURE_HSTS_PRELOAD is False
        assert settings_module.SILENCED_SYSTEM_CHECKS == ["security.W021"]


def test_hsts_preload_opt_in_keeps_the_check_active():
    """DJANGO_SECURE_HSTS_PRELOAD turns preload on and silences nothing."""
    env = {**PRODUCTION_ENV, "DJANGO_SECURE_HSTS_PRELOAD": "true"}
    with mock.patch.dict(os.environ, env, clear=True):
        settings_module = reload_settings()
        assert settings_module.SECURE_HSTS_PRELOAD is True
        assert settings_module.SILENCED_SYSTEM_CHECKS == []


def test_development_mode_silences_no_checks():
    """With DEBUG on, no system checks are silenced."""
    with mock.patch.dict(os.environ, {"DJANGO_DEBUG": "True"}, clear=True):
        settings_module = reload_settings()
        assert settings_module.DEBUG is True
        assert settings_module.SILENCED_SYSTEM_CHECKS == []


def test_whitenoise_autorefresh_follows_debug():
    """WhiteNoise reads from the finders in development and from staticfiles/ in production."""
    with mock.patch.dict(os.environ, {"DJANGO_DEBUG": "True"}, clear=True):
        assert reload_settings().WHITENOISE_AUTOREFRESH is True
    with mock.patch.dict(os.environ, PRODUCTION_ENV, clear=True):
        assert reload_settings().WHITENOISE_AUTOREFRESH is False


@pytest.mark.django_db
def test_requests_do_not_warn_about_missing_staticfiles(client, recwarn):
    """A request in the test runner raises no WhiteNoise "No directory at" warning."""
    client.get("/")
    assert not [w for w in recwarn if "No directory at" in str(w.message)]


@pytest.fixture(autouse=True)
def restore_settings():
    """Ensure config.settings is reloaded back to current test environment defaults."""
    yield
    reload_settings()
