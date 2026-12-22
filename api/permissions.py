from rest_framework.permissions import BasePermission

from accounts.models import MemberProfile


class IsMember(BasePermission):
    """Logged in with a member profile, which becomes request.member."""

    message = "This account has no member profile."

    def has_permission(self, request, view) -> bool:
        if not request.user.is_authenticated:
            return False
        request.member = (
            MemberProfile.objects.select_related("user", "organization", "campus")
            .filter(user=request.user)
            .first()
        )
        return request.member is not None


class IsVerifiedMember(IsMember):
    """Also needs a confirmed email, like the Matches page."""

    def has_permission(self, request, view) -> bool:
        if not super().has_permission(request, view):
            return False
        self.message = "Confirm your email address first."
        return request.member.is_verified
