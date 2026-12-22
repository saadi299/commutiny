"""Pages for managing your own weekly timetable."""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import profile_required
from timetables.csv_import import ImportProblem, import_timetable
from timetables.forms import ClassBlockForm, CopyDayForm, ImportForm
from timetables.models import ClassBlock
from timetables.services import commute_days, copy_day, week_grid


def group_by_weekday(blocks) -> list[dict]:
    """[{'weekday': 0, 'name': 'Monday', 'classes': [...]}, ...] for days that have classes."""
    days: dict[int, dict] = {}
    for b in blocks:
        days.setdefault(
            b.weekday, {"weekday": b.weekday, "name": b.get_weekday_display(), "classes": []}
        )
        days[b.weekday]["classes"].append(b)
    return [days[k] for k in sorted(days)]


@profile_required
def timetable(request: HttpRequest) -> HttpResponse:
    """The member's own classes as a weekly grid and grouped by weekday."""
    blocks = ClassBlock.objects.filter(profile=request.member).select_related("campus")
    return render(
        request,
        "timetables/timetable.html",
        {
            "days": group_by_weekday(blocks),
            "has_classes": bool(blocks),
            "commute": list(commute_days(blocks).values()),
            "grid": week_grid(blocks),
        },
    )


@profile_required
def add_class(request: HttpRequest) -> HttpResponse:
    form = ClassBlockForm(request.POST or None, member=request.member)
    if request.method == "POST" and form.is_valid():
        block = form.save()
        messages.success(request, f"Added {block.course_code} on {block.get_weekday_display()}.")
        return redirect("timetables:timetable")
    return render(request, "timetables/class_form.html", {"form": form, "title": "Add a class"})


def _own_block(request: HttpRequest, pk: int) -> ClassBlock:
    """A class of the logged-in member, or 404 for anyone else's."""
    return get_object_or_404(ClassBlock, pk=pk, profile=request.member)


@profile_required
def edit_class(request: HttpRequest, pk: int) -> HttpResponse:
    block = _own_block(request, pk)
    form = ClassBlockForm(request.POST or None, instance=block, member=request.member)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Updated {block.course_code}.")
        return redirect("timetables:timetable")
    return render(request, "timetables/class_form.html", {"form": form, "title": "Edit class"})


@profile_required
def delete_class(request: HttpRequest, pk: int) -> HttpResponse:
    block = _own_block(request, pk)
    if request.method == "POST":
        block.delete()
        messages.success(request, f"Deleted {block.course_code}.")
        return redirect("timetables:timetable")
    return render(request, "timetables/class_confirm_delete.html", {"block": block})


@profile_required
def copy_day_view(request: HttpRequest) -> HttpResponse:
    """Copy every class on one of your days onto other days of the week."""
    form = CopyDayForm(request.POST or None, member=request.member)
    if not form.fields["from_weekday"].choices:
        messages.info(request, "Add a class first, then you can copy its day.")
        return redirect("timetables:timetable")
    if request.method == "POST" and form.is_valid():
        result = copy_day(
            request.member, form.cleaned_data["from_weekday"], form.cleaned_data["to_weekdays"]
        )
        if result.created:
            messages.success(request, f"Copied {len(result.created)} class(es).")
        for block, weekday in result.skipped:
            messages.warning(
                request,
                f"Skipped {block.course_code} on {dict(ClassBlock.WEEKDAYS)[weekday]}: "
                "it would overlap a class already there.",
            )
        return redirect("timetables:timetable")
    return render(request, "timetables/copy_day.html", {"form": form})


@profile_required
def import_classes(request: HttpRequest) -> HttpResponse:
    """Add classes from a CSV file."""
    form = ImportForm(request.POST or None, request.FILES or None)
    problems = []
    if request.method == "POST" and form.is_valid():
        try:
            added, existing = import_timetable(request.member, form.cleaned_data["file"].read())
        except ImportProblem as exc:
            problems = exc.problems
        else:
            note = f" {existing} were already there." if existing else ""
            messages.success(request, f"Imported {added} class(es).{note}")
            return redirect("timetables:timetable")
    return render(request, "timetables/import.html", {"form": form, "problems": problems})
