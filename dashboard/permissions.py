from collections.abc import Callable
from functools import wraps

from django.http import Http404, HttpRequest, HttpResponse

from accounts.permissions import profile_required


def org_admin_required(view: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
    """Only organization admins with a confirmed email; everyone else gets a 404.

    The organization is available as request.organization. Views must use it for
    every query, so an admin never reaches another organization's data.
    """

    @profile_required
    @wraps(view)
    def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if not (request.member.is_org_admin and request.member.is_verified):
            raise Http404
        request.organization = request.member.organization
        return view(request, *args, **kwargs)

    return wrapper
