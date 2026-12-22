"""Public pages about the organizations that use Commutiny."""

from django.contrib import messages
from django.db.models import Count, Prefetch, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from organizations.forms import OrganizationRequestForm
from organizations.models import Campus, EmailDomain, Organization


def active_organizations():
    """Active organizations with their domains and campus count, in two queries."""
    return (
        Organization.objects.filter(is_active=True)
        .annotate(campus_count=Count("campuses", distinct=True))
        .prefetch_related(
            Prefetch("email_domains", queryset=EmailDomain.objects.order_by("domain"))
        )
        .order_by("name")
    )


def organization_list(request: HttpRequest) -> HttpResponse:
    """List every active organization members can join, with optional search and province filter."""
    query = request.GET.get("q", "").strip()
    province = request.GET.get("province", "").strip()

    organizations = active_organizations()

    if query:
        organizations = organizations.filter(Q(name__icontains=query) | Q(code__icontains=query))

    if province:
        organizations = organizations.filter(province=province)

    return render(
        request,
        "organizations/organization_list.html",
        {
            "organizations": organizations,
            "query": query,
            "selected_province": province,
            "provinces": Organization.province.field.choices,
        },
    )


def organization_detail(request: HttpRequest, code: str) -> HttpResponse:
    """Show details for an active organization, including its campuses and email domains."""
    organization = get_object_or_404(
        Organization.objects.filter(is_active=True).prefetch_related(
            Prefetch("campuses", queryset=Campus.objects.order_by("name")),
            Prefetch("email_domains", queryset=EmailDomain.objects.order_by("domain")),
        ),
        code=code,
    )
    return render(
        request,
        "organizations/organization_detail.html",
        {"organization": organization},
    )


def organization_request(request: HttpRequest) -> HttpResponse:
    """Public form allowing visitors to request adding a new organization."""
    if request.method == "POST":
        form = OrganizationRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you! Your request to add an organization has been submitted. "
                "We will review it and follow up via email.",
            )
            return redirect("organizations:list")
    else:
        form = OrganizationRequestForm()

    return render(
        request,
        "organizations/organization_request.html",
        {"form": form},
    )
