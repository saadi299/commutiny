from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render

from organizations.views import active_organizations

HOW_IT_WORKS = [
    {
        "title": "Join with your school email",
        "body": "Your email domain puts you in your organization automatically.",
        "icon": "mail",
    },
    {
        "title": "Add your timetable and postal code",
        "body": "We only use the first part of your postal code to find people nearby.",
        "icon": "calendar",
    },
    {
        "title": "Get matched and share the ride",
        "body": "See classmates near you with similar schedules and send a carpool request.",
        "icon": "car",
    },
]

FEATURES = [
    {
        "icon": "calendar",
        "title": "Matched by timetable",
        "body": "Riders and drivers are paired by the days and times they are actually on campus.",
    },
    {
        "icon": "pin",
        "title": "Close to home",
        "body": "Distance uses a rough point for your postal code, never your address.",
    },
    {
        "icon": "shield",
        "title": "Only your community",
        "body": "Everyone signs up with a verified school email, so you ride with your own campus.",
    },
    {
        "icon": "refresh",
        "title": "Adapts when schedules change",
        "body": "Change a class and your matches update. Carpools that no longer fit are flagged.",
    },
    {
        "icon": "money",
        "title": "Split the cost of the commute",
        "body": "Share gas and parking with people going your way. No surge pricing, no fees.",
    },
    {
        "icon": "star",
        "title": "Rate, report or block",
        "body": "Rate partners after a ride, and report or block anyone who bothers you.",
    },
]


def home(request: HttpRequest) -> HttpResponse:
    organizations = list(active_organizations())
    context = {
        "steps": HOW_IT_WORKS,
        "features": FEATURES,
        "organizations": organizations,
        "organization_count": len(organizations),
        "campus_count": sum(o.campus_count for o in organizations),
    }
    return render(request, "core/home.html", context)


def about(request: HttpRequest) -> HttpResponse:
    """Explains who Commutiny is for, matching logic, and privacy commitments."""
    return render(request, "core/about.html")


def health(request: HttpRequest) -> JsonResponse:
    """Lightweight check used by CI and hosting platforms."""
    return JsonResponse({"status": "ok"})
