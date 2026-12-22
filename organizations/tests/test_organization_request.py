"""Tests for the organization request model, form, view, and admin."""

import pytest
from django.contrib.admin.sites import site
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from organizations.admin import OrganizationRequestAdmin
from organizations.forms import OrganizationRequestForm
from organizations.models import OrganizationRequest

User = get_user_model()


@pytest.mark.django_db
class TestOrganizationRequestModel:
    """Test the OrganizationRequest model methods and properties."""

    def test_create_and_str(self):
        """Test creating an OrganizationRequest instance and its string representation."""
        req = OrganizationRequest.objects.create(
            organization_name="University of Victoria",
            email_domain="uvic.ca",
            contact_email="jane@uvic.ca",
            message="Please add UVic!",
        )
        assert req.status == OrganizationRequest.STATUS_NEW
        assert str(req) == "University of Victoria (new)"
        assert req.created_at is not None

    def test_domain_normalization(self):
        """Domain is stripped and lowercased on save."""
        req = OrganizationRequest.objects.create(
            organization_name="York University",
            email_domain="  YorKU.CA  ",
            contact_email="test@yorku.ca",
        )
        assert req.email_domain == "yorku.ca"


@pytest.mark.django_db
class TestOrganizationRequestForm:
    """Test validation in the OrganizationRequestForm."""

    def test_valid_form(self):
        """A valid payload passes form validation."""
        data = {
            "organization_name": "Simon Fraser University",
            "email_domain": "sfu.ca",
            "contact_email": "student@sfu.ca",
            "message": "Lots of commuters from Surrey to Burnaby.",
        }
        form = OrganizationRequestForm(data=data)
        assert form.is_valid()
        instance = form.save()
        assert instance.organization_name == "Simon Fraser University"
        assert instance.email_domain == "sfu.ca"
        assert instance.contact_email == "student@sfu.ca"
        assert instance.status == OrganizationRequest.STATUS_NEW

    def test_invalid_domain_rejected(self):
        """Invalid domain format should fail form validation."""
        data = {
            "organization_name": "Invalid Domain U",
            "email_domain": "not-a-valid-domain",
            "contact_email": "admin@invalid.ca",
            "message": "",
        }
        form = OrganizationRequestForm(data=data)
        assert not form.is_valid()
        assert "email_domain" in form.errors

    def test_invalid_email_rejected(self):
        """Invalid contact email address should fail form validation."""
        data = {
            "organization_name": "Invalid Email U",
            "email_domain": "valid.ca",
            "contact_email": "not-an-email",
            "message": "",
        }
        form = OrganizationRequestForm(data=data)
        assert not form.is_valid()
        assert "contact_email" in form.errors


@pytest.mark.django_db
class TestOrganizationRequestView:
    """Test the public organization request view."""

    def test_get_request_page_renders_form(self, client: Client):
        """GET /organizations/request/ displays the request form."""
        url = reverse("organizations:request")
        response = client.get(url)
        assert response.status_code == 200
        assert "form" in response.context
        assert isinstance(response.context["form"], OrganizationRequestForm)
        assert "request an organization" in response.content.decode("utf-8").lower()

    def test_csrf_token_present(self, client: Client):
        """Form page contains a CSRF token for security."""
        url = reverse("organizations:request")
        response = client.get(url)
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        assert 'name="csrfmiddlewaretoken"' in content or "name='csrfmiddlewaretoken'" in content

    def test_csrf_protection_enforced(self):
        """POST without CSRF cookie/token must be rejected when csrf_checks are enabled."""
        csrf_client = Client(enforce_csrf_checks=True)
        url = reverse("organizations:request")
        response = csrf_client.post(
            url,
            {
                "organization_name": "McMaster University",
                "email_domain": "mcmaster.ca",
                "contact_email": "student@mcmaster.ca",
                "message": "Please add Mac!",
            },
        )
        assert response.status_code == 403

    def test_valid_submission_redirects_and_saves(self, client: Client):
        """Submitting a valid request creates a record, displays a flash message, and redirects."""
        url = reverse("organizations:request")
        payload = {
            "organization_name": "Western University",
            "email_domain": "uwo.ca",
            "contact_email": "student@uwo.ca",
            "message": "Large commuter population.",
        }
        response = client.post(url, payload, follow=True)
        assert response.status_code == 200
        # Redirected to organizations:list
        assert response.redirect_chain[0][0] == reverse("organizations:list")

        # Database record created
        req = OrganizationRequest.objects.get(email_domain="uwo.ca")
        assert req.organization_name == "Western University"
        assert req.contact_email == "student@uwo.ca"
        assert req.status == OrganizationRequest.STATUS_NEW

        # Flash message shown
        messages = list(response.context["messages"])
        assert len(messages) >= 1
        assert "Thank you" in messages[0].message

    def test_invalid_submission_redisplays_errors(self, client: Client):
        """Submitting an invalid form redisplays with error messages without redirecting."""
        url = reverse("organizations:request")
        payload = {
            "organization_name": "Invalid Form Test",
            "email_domain": "invalid_domain",
            "contact_email": "invalid-email",
            "message": "",
        }
        response = client.post(url, payload)
        assert response.status_code == 200
        assert not OrganizationRequest.objects.filter(
            organization_name="Invalid Form Test"
        ).exists()
        form = response.context["form"]
        assert not form.is_valid()
        assert "email_domain" in form.errors
        assert "contact_email" in form.errors


@pytest.mark.django_db
class TestOrganizationRequestAdmin:
    """Test Django admin configuration and status filtering for OrganizationRequest."""

    def test_admin_registration_and_filters(self):
        """OrganizationRequest is registered with status filter and search fields."""
        admin_instance = site._registry.get(OrganizationRequest)
        assert admin_instance is not None
        assert isinstance(admin_instance, OrganizationRequestAdmin)
        assert "status" in admin_instance.list_filter
        assert "organization_name" in admin_instance.search_fields

    def test_admin_changelist_status_filter(self, client: Client):
        """Admin changelist can filter organization requests by status."""
        admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="adminpassword123",
        )
        client.force_login(admin_user)

        OrganizationRequest.objects.create(
            organization_name="New University",
            email_domain="new.ca",
            contact_email="new@new.ca",
            status=OrganizationRequest.STATUS_NEW,
        )
        OrganizationRequest.objects.create(
            organization_name="Approved College",
            email_domain="approved.ca",
            contact_email="app@approved.ca",
            status=OrganizationRequest.STATUS_APPROVED,
        )

        changelist_url = reverse("admin:organizations_organizationrequest_changelist")

        # View filtered by new
        res_new = client.get(changelist_url, {"status__exact": OrganizationRequest.STATUS_NEW})
        assert res_new.status_code == 200
        content_new = res_new.content.decode("utf-8")
        assert "New University" in content_new
        assert "Approved College" not in content_new

        # View filtered by approved
        res_app = client.get(changelist_url, {"status__exact": OrganizationRequest.STATUS_APPROVED})
        assert res_app.status_code == 200
        content_app = res_app.content.decode("utf-8")
        assert "Approved College" in content_app
        assert "New University" not in content_app
