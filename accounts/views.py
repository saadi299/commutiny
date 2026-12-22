"""Sign-up and account pages."""

from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.forms import DeleteAccountForm, ProfileForm, SignUpForm
from accounts.models import MemberProfile
from accounts.permissions import profile_required
from accounts.verification import profile_for_token, send_verification_email
from matching.geo import update_home_location


def signup(request: HttpRequest) -> HttpResponse:
    """Create a login and a member profile in the organization of the email domain."""
    if request.user.is_authenticated:
        return redirect("core:home")
    initial = {"email": request.GET.get("email", "").strip()[:254]}
    form = SignUpForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        with transaction.atomic():
            user = get_user_model().objects.create_user(
                username=email,
                email=email,
                password=form.cleaned_data["password1"],
                first_name=form.cleaned_data["first_name"].strip(),
            )
            profile = MemberProfile.objects.create(
                user=user,
                organization=form.organization,
                campus=form.organization.campuses.order_by("name").first(),
            )
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        send_verification_email(request, profile)
        messages.success(
            request,
            f"Welcome! You joined {form.organization.name}. "
            "Check your email to confirm your address.",
        )
        return redirect("accounts:profile")
    return render(request, "accounts/signup.html", {"form": form})


def verify_email(request: HttpRequest, token: str) -> HttpResponse:
    """Mark the member verified when the signed link is valid and not expired."""
    profile = profile_for_token(token)
    if profile is None:
        messages.error(request, "This confirmation link is invalid or has expired.")
        return redirect("core:home")
    if not profile.is_verified:
        profile.is_verified = True
        profile.save(update_fields=["is_verified"])
    messages.success(request, "Your email is confirmed. You can now see your matches.")
    return redirect("core:home")


@login_required
@require_POST
def resend_verification(request: HttpRequest) -> HttpResponse:
    profile = MemberProfile.objects.filter(user=request.user).first()
    if profile and not profile.is_verified:
        send_verification_email(request, profile)
        messages.success(request, f"We sent a new confirmation link to {request.user.email}.")
    return redirect("core:home")


@profile_required
def profile(request: HttpRequest) -> HttpResponse:
    """The member's own profile. Shows only the postal area, never the full code."""
    return render(request, "accounts/profile.html", {"member": request.member})


@profile_required
def profile_edit(request: HttpRequest) -> HttpResponse:
    member = request.member
    form = ProfileForm(request.POST or None, instance=member)
    if request.method == "POST" and form.is_valid():
        postal_changed = "home_postal_code" in form.changed_data
        member = form.save()
        if postal_changed:
            update_home_location(member)
        messages.success(request, "Your profile was saved.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile_edit.html", {"form": form, "member": member})


@profile_required
def delete_account(request: HttpRequest) -> HttpResponse:
    """Permanently delete the member's own login and everything linked to it.

    Deleting the user cascades to the member profile, classes, commute times,
    carpool requests, carpools they drive and carpool memberships.
    """
    form = DeleteAccountForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        user = request.user
        with transaction.atomic():
            logout(request)
            user.delete()
        messages.success(request, "Your account and all your data were deleted.")
        return redirect("core:home")
    return render(request, "accounts/delete_account.html", {"form": form, "member": request.member})
