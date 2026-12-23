"""The Matches pages: people at your campus who could share your commute."""

from collections.abc import Callable
from functools import wraps

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import profile_required
from carpools.feedback import positive_tag_counts
from carpools.models import CarpoolRequest
from matching.forms import MatchFilterForm, MatchingPreferenceForm
from matching.map import match_map
from matching.models import MatchingPreference
from matching.services import (
    candidates_for,
    match_with,
    ranked_matches,
    recent_changes,
    score_parts,
)
from timetables.services import commute_times

WEEKDAYS_SHORT = list(enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]))


def verified_required(view: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """Like profile_required, and shows "Confirm your email first" to unverified members."""

    @profile_required
    @wraps(view)
    def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if not request.member.is_verified:
            return render(request, "matching/verify_first.html", status=403)
        return view(request, *args, **kwargs)

    return wrapper


@verified_required
def match_list(request: HttpRequest) -> HttpResponse:
    form = MatchFilterForm(request.GET)
    filters = form.filters()
    matches = ranked_matches(request.member, **filters)
    return render(
        request,
        "matching/match_list.html",
        {
            "matches": matches,
            "map_data": match_map(request.member, matches),
            "weekdays": WEEKDAYS_SHORT,
            "member": request.member,
            "filter_form": form,
            "filtered": bool(filters),
            "change_count": len(recent_changes(request.member)),
        },
    )


@verified_required
def match_detail(request: HttpRequest, pk: int) -> HttpResponse:
    """Why one candidate fits: score breakdown and the times on the days you share."""
    member = request.member
    other = get_object_or_404(candidates_for(member), pk=pk)
    match = match_with(member, other)
    mine, theirs = commute_times(member), commute_times(other)
    schedule_points, distance_points = score_parts(match.shared_days, match.distance_km)
    return render(
        request,
        "matching/match_detail.html",
        {
            "match": match,
            "days": [{"mine": mine[d], "theirs": theirs[d]} for d in match.shared_days],
            "schedule_points": schedule_points,
            "distance_points": distance_points,
            "interest_points": match.score - schedule_points - distance_points,
            "praise": positive_tag_counts([other.pk]).get(other.pk, []),
            "pending": CarpoolRequest.pending_between(member, other).exists(),
        },
    )


@verified_required
def preferences(request: HttpRequest) -> HttpResponse:
    form = MatchingPreferenceForm(
        request.POST or None, instance=MatchingPreference.for_member(request.member)
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your matching preferences were saved.")
        return redirect("matching:list")
    return render(request, "matching/preferences.html", {"form": form})


@verified_required
def changes(request: HttpRequest) -> HttpResponse:
    """New, better, weaker and lost matches of the last two weeks."""
    ranked_matches(request.member)  # make sure the latest changes are noticed
    return render(request, "matching/changes.html", {"changes": recent_changes(request.member)})
