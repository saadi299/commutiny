"""Email verification with signed, expiring links (no database table needed)."""

from django.core import signing
from django.core.mail import send_mail
from django.http import HttpRequest
from django.urls import reverse

from accounts.models import MemberProfile

SALT = "accounts.verify-email"
MAX_AGE_SECONDS = 3 * 24 * 60 * 60  # links work for 3 days


def make_token(profile: MemberProfile) -> str:
    return signing.dumps({"p": profile.pk, "e": profile.user.email}, salt=SALT)


def profile_for_token(token: str) -> MemberProfile | None:
    """Return the profile a valid, unexpired token belongs to, else None."""
    try:
        data = signing.loads(token, salt=SALT, max_age=MAX_AGE_SECONDS)
    except signing.BadSignature:  # includes SignatureExpired
        return None
    profile = MemberProfile.objects.select_related("user").filter(pk=data.get("p")).first()
    if profile is None or profile.user.email != data.get("e"):
        return None
    return profile


def send_verification_email(request: HttpRequest, profile: MemberProfile) -> None:
    link = request.build_absolute_uri(reverse("accounts:verify", args=[make_token(profile)]))
    send_mail(
        subject="Confirm your Commutiny email",
        message=(
            f"Hi {profile.first_name},\n\n"
            f"Confirm your email to start matching with people from {profile.organization.name}:\n"
            f"{link}\n\nThe link works for 3 days."
        ),
        from_email=None,
        recipient_list=[profile.user.email],
    )
