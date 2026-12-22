"""Report and block other members."""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.permissions import profile_required
from safety import services
from safety.forms import ReportForm
from safety.models import Block


@profile_required
def report(request: HttpRequest, pk: int) -> HttpResponse:
    other = get_object_or_404(services.known_to(request.member), pk=pk)
    form = ReportForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.instance.reporter = request.member
        form.instance.reported = other
        form.save()
        if form.cleaned_data["also_block"]:
            services.block(request.member, other)
        messages.success(
            request, f"Thank you. The admins of {other.organization.name} can now see your report."
        )
        return redirect("matching:list")
    return render(request, "safety/report.html", {"form": form, "other": other})


@profile_required
def block(request: HttpRequest, pk: int) -> HttpResponse:
    other = get_object_or_404(services.known_to(request.member), pk=pk)
    if request.method == "POST":
        services.block(request.member, other)
        messages.success(request, f"You blocked {other.first_name}.")
        return redirect("safety:blocked")
    return render(request, "safety/block.html", {"other": other})


@profile_required
def blocked(request: HttpRequest) -> HttpResponse:
    """Everyone the member blocked."""
    blocks = Block.objects.filter(blocker=request.member).select_related("blocked__user")
    return render(request, "safety/blocked.html", {"blocks": blocks})


@profile_required
@require_POST
def unblock(request: HttpRequest, pk: int) -> HttpResponse:
    row = get_object_or_404(Block, blocker=request.member, blocked_id=pk)
    services.unblock(request.member, row.blocked)
    messages.success(request, f"You unblocked {row.blocked.first_name}.")
    return redirect("safety:blocked")
