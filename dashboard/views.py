"""Pages for organization admins. Everything is limited to request.organization."""

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import MemberProfile
from accounts.permissions import for_organization
from carpools.feedback import private_feedback, tag_labels
from carpools.models import Carpool, CarpoolMember, CarpoolRequest
from dashboard.forms import CampusForm
from dashboard.permissions import org_admin_required
from organizations.models import Campus
from safety.models import Report

MEMBERS_PER_PAGE = 50


def campus_bars(organization) -> list[dict]:
    """Members per campus, largest first, with a bar width relative to the largest."""
    rows = [
        {"name": c.name, "count": c.member_count}
        for c in Campus.objects.filter(organization=organization)
        .annotate(member_count=Count("members"))
        .order_by("-member_count", "name")
    ]
    without = MemberProfile.objects.filter(organization=organization, campus=None).count()
    if without:
        rows.append({"name": "No campus chosen", "count": without})
    top = max((r["count"] for r in rows), default=0) or 1
    for row in rows:
        row["percent"] = round(100 * row["count"] / top)
    return rows


def visible_reports(member: MemberProfile):
    """Reports about the admin's organization, except any about the admin themselves."""
    return for_organization(
        Report.objects.all(), member.organization, "reported__organization"
    ).exclude(reported=member)


@org_admin_required
def overview(request: HttpRequest) -> HttpResponse:
    org = request.organization
    members = for_organization(MemberProfile.objects.all(), org)
    stats = [
        ("Members", members.count()),
        ("Confirmed email", members.filter(is_verified=True).count()),
        ("With a timetable", members.filter(classes__isnull=False).distinct().count()),
        ("Carpools", Carpool.objects.filter(driver__organization=org).count()),
        (
            "Riders in carpools",
            CarpoolMember.objects.filter(profile__organization=org)
            .values("profile")
            .distinct()
            .count(),
        ),
        (
            "Waiting requests",
            CarpoolRequest.objects.filter(
                receiver__organization=org, status=CarpoolRequest.PENDING
            ).count(),
        ),
    ]
    return render(
        request,
        "dashboard/overview.html",
        {
            "organization": org,
            "stats": stats,
            "campuses": campus_bars(org),
            "open_reports": visible_reports(request.member).filter(status=Report.OPEN).count(),
        },
    )


@org_admin_required
def member_list(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()
    members = (
        for_organization(MemberProfile.objects.all(), request.organization)
        .select_related("user", "campus")
        .order_by("user__first_name", "user__username")
    )
    if query:
        members = members.filter(
            Q(user__first_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(campus__name__icontains=query)
        )
    page = Paginator(members, MEMBERS_PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "dashboard/members.html", {"page": page, "query": query})


@org_admin_required
def campus_list(request: HttpRequest) -> HttpResponse:
    campuses = Campus.objects.filter(organization=request.organization).order_by("name")
    return render(request, "dashboard/campuses.html", {"campuses": campuses})


@org_admin_required
def campus_edit(request: HttpRequest, pk: int | None = None) -> HttpResponse:
    """Add a campus (no pk) or edit one."""
    campus = get_object_or_404(Campus, pk=pk, organization=request.organization) if pk else None
    form = CampusForm(request.POST or None, instance=campus, organization=request.organization)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, f"{saved.name} was saved.")
        return redirect("dashboard:campuses")
    return render(request, "dashboard/campus_form.html", {"form": form, "campus": campus})


@org_admin_required
@require_POST
def campus_delete(request: HttpRequest, pk: int) -> HttpResponse:
    """Delete a campus nobody uses. Deleting a used one would delete members' classes."""
    campus = get_object_or_404(Campus, pk=pk, organization=request.organization)
    if campus.members.exists() or campus.classes.exists() or campus.carpools.exists():
        messages.error(request, f"{campus.name} is in use, so it cannot be deleted.")
    else:
        campus.delete()
        messages.success(request, f"{campus.name} was deleted.")
    return redirect("dashboard:campuses")


@org_admin_required
def report_list(request: HttpRequest) -> HttpResponse:
    reports = visible_reports(request.member).select_related("reported__user", "reporter__user")
    page = Paginator(reports.order_by("status", "-created_at"), MEMBERS_PER_PAGE).get_page(
        request.GET.get("page")
    )
    feedback = [
        {"rating": r, "tags": tag_labels(r)} for r in private_feedback(request.organization)[:50]
    ]
    return render(request, "dashboard/reports.html", {"page": page, "feedback": feedback})


@org_admin_required
@require_POST
def report_review(request: HttpRequest, pk: int) -> HttpResponse:
    report = get_object_or_404(visible_reports(request.member), pk=pk, status=Report.OPEN)
    report.status = Report.REVIEWED
    report.reviewed_at = timezone.now()
    report.save(update_fields=["status", "reviewed_at"])
    messages.success(request, "The report was marked as reviewed.")
    return redirect("dashboard:reports")


@org_admin_required
@require_POST
def cross_org(request: HttpRequest) -> HttpResponse:
    """Switch matching with nearby organizations on or off."""
    org = request.organization
    org.allow_cross_org = request.POST.get("allow") == "yes" or request.POST.get(
        "allow_cross_org"
    ) in ("1", "true", "yes", "on")
    org.save(update_fields=["allow_cross_org"])
    state = "on" if org.allow_cross_org else "off"
    messages.success(request, f"Matching with nearby organizations is now {state}.")
    return redirect("dashboard:overview")
