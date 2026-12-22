"""Carpool requests: asking a match to share the ride."""

from django.contrib import messages
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import MemberProfile
from accounts.permissions import profile_required
from carpools.forms import RatingForm, SeatsForm
from carpools.models import Carpool, CarpoolMember, CarpoolRequest, Rating
from carpools.ratings import can_rate
from carpools.services import (
    CannotAccept,
    accept_request,
    carpools_for,
    commute_news,
    riders_without_shared_day,
    set_seats,
    shared_weekdays,
    weekday_names,
)
from matching.map import carpool_map
from matching.services import candidates_for


@profile_required
@require_POST
def send_request(request: HttpRequest, profile_id: int) -> HttpResponse:
    """Ask a match to carpool. Only verified members can ask, and only their candidates."""
    member = request.member
    if not member.is_verified:
        raise Http404
    receiver = get_object_or_404(candidates_for(member), pk=profile_id)
    if CarpoolRequest.pending_between(member, receiver).exists():
        messages.info(request, f"You already have a pending request with {receiver.first_name}.")
        return redirect("matching:list")
    CarpoolRequest.objects.create(
        sender=member, receiver=receiver, message=request.POST.get("message", "").strip()[:300]
    )
    messages.success(request, f"Request sent to {receiver.first_name}.")
    return redirect("matching:list")


@profile_required
def inbox(request: HttpRequest) -> HttpResponse:
    """Requests the member received (default tab) or sent."""
    tab = "sent" if request.GET.get("tab") == "sent" else "received"
    member = request.member
    if tab == "sent":
        reqs = CarpoolRequest.objects.filter(sender=member).select_related("receiver__user")
    else:
        reqs = CarpoolRequest.objects.filter(receiver=member).select_related("sender__user")
    return render(request, "carpools/inbox.html", {"tab": tab, "carpool_requests": reqs})


# action -> (who may do it, new status, message)
ACTIONS = {
    "accept": ("receiver", CarpoolRequest.ACCEPTED, "You accepted {name}'s request."),
    "decline": ("receiver", CarpoolRequest.DECLINED, "You declined {name}'s request."),
    "cancel": ("sender", CarpoolRequest.CANCELLED, "You cancelled your request to {name}."),
}


@profile_required
@require_POST
def respond(request: HttpRequest, pk: int, action: str) -> HttpResponse:
    """Accept or decline (receiver) or cancel (sender) a pending request."""
    if action not in ACTIONS:
        raise Http404
    role, status, text = ACTIONS[action]
    carpool_request = get_object_or_404(
        CarpoolRequest.objects.select_related("sender__user", "receiver__user"),
        pk=pk,
        status=CarpoolRequest.PENDING,
        **{role: request.member},
    )
    if action == "accept":
        try:
            accept_request(carpool_request)
        except CannotAccept as exc:
            messages.error(request, str(exc))
            return redirect("carpools:inbox")
    else:
        apply_status(carpool_request, status)
    other = carpool_request.sender if role == "receiver" else carpool_request.receiver
    messages.success(request, text.format(name=other.first_name))
    return redirect(f"{reverse('carpools:inbox')}{'?tab=sent' if role == 'sender' else ''}")


def apply_status(carpool_request: CarpoolRequest, status: str) -> None:
    carpool_request.status = status
    carpool_request.responded_at = timezone.now()
    carpool_request.save(update_fields=["status", "responded_at"])


@profile_required
def my_carpools(request: HttpRequest) -> HttpResponse:
    """Carpools the member drives or rides in."""
    carpools = list(carpools_for(request.member))
    news = commute_news(request.member, carpools)
    rows = [
        {
            "carpool": c,
            "is_driver": c.driver_id == request.member.pk,
            "riders": [m.profile for m in c.members.all()],
            "days": weekday_names(shared_weekdays(c)),
            "news": [
                (person.first_name, change.summary)
                for person in [c.driver, *(m.profile for m in c.members.all())]
                for change in news.get(person.pk, [])
            ],
            "misfits": [
                p for p in riders_without_shared_day(c) if request.member.pk in (c.driver_id, p.pk)
            ],
            "seats_form": SeatsForm(initial={"seats": c.seats}, auto_id=f"seats-{c.pk}"),
            "map_data": carpool_map(request.member, c),
            "map_id": f"carpool-map-{c.pk}",
            "empty_seats": range(max(c.seats - c.members.count(), 0)),
        }
        for c in carpools
    ]
    return render(request, "carpools/my_carpools.html", {"rows": rows})


@profile_required
@require_POST
def change_seats(request: HttpRequest, pk: int) -> HttpResponse:
    """The driver sets how many riders fit in the car."""
    carpool = get_object_or_404(Carpool, pk=pk, driver=request.member)
    form = SeatsForm(request.POST)
    if not form.is_valid():
        messages.error(request, f"Choose between 1 and {Carpool.MAX_SEATS} seats.")
    elif set_seats(carpool, form.cleaned_data["seats"]):
        messages.success(request, "Your seats were updated.")
    else:
        messages.error(request, "You have more riders than that. Remove a rider first.")
    return redirect("carpools:list")


def _confirm(request: HttpRequest, title: str, text: str, button: str) -> HttpResponse:
    return render(
        request, "carpools/confirm.html", {"title": title, "text": text, "button": button}
    )


@profile_required
def leave(request: HttpRequest, pk: int) -> HttpResponse:
    """A rider leaves a carpool."""
    membership = get_object_or_404(
        CarpoolMember.objects.select_related("carpool__driver__user"),
        carpool_id=pk,
        profile=request.member,
    )
    driver = membership.carpool.driver.first_name
    if request.method == "POST":
        membership.delete()
        messages.success(request, f"You left {driver}'s carpool.")
        return redirect("carpools:list")
    text = "Your seat becomes free. To come back, you need to send a new request."
    return _confirm(request, f"Leave {driver}'s carpool?", text, "Leave carpool")


@profile_required
def remove_rider(request: HttpRequest, pk: int, profile_id: int) -> HttpResponse:
    """The driver removes a rider."""
    membership = get_object_or_404(
        CarpoolMember.objects.select_related("profile__user"),
        carpool_id=pk,
        carpool__driver=request.member,
        profile_id=profile_id,
    )
    name = membership.profile.first_name
    if request.method == "POST":
        membership.delete()
        messages.success(request, f"{name} is no longer in your carpool.")
        return redirect("carpools:list")
    text = "Their seat becomes free, and you no longer see each other's contact details."
    return _confirm(request, f"Remove {name} from your carpool?", text, "Remove rider")


@profile_required
def end(request: HttpRequest, pk: int) -> HttpResponse:
    """The driver ends the whole carpool."""
    carpool = get_object_or_404(Carpool, pk=pk, driver=request.member)
    if request.method == "POST":
        carpool.delete()
        messages.success(request, "Your carpool has ended.")
        return redirect("carpools:list")
    text = "Every rider leaves the carpool. This cannot be undone."
    return _confirm(request, "End this carpool?", text, "End carpool")


@profile_required
def rate(request: HttpRequest, profile_id: int) -> HttpResponse:
    """Give a carpool partner one to five stars, or change an earlier rating."""
    other = get_object_or_404(MemberProfile.objects.select_related("user"), pk=profile_id)
    if not can_rate(request.member, other):
        raise Http404
    rating = Rating.objects.filter(rater=request.member, rated=other).first()
    form = RatingForm(
        request.POST or None, instance=rating or Rating(rater=request.member, rated=other)
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Your rating of {other.first_name} was saved.")
        return redirect("carpools:list")
    return render(request, "carpools/rate.html", {"form": form, "other": other})
