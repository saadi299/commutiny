"""REST API, version 1. It never shows more than the website does."""

from django.contrib import messages
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from rest_framework import viewsets
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import profile_required
from api.permissions import IsMember, IsVerifiedMember
from api.serializers import ClassBlockSerializer, MatchSerializer, MeSerializer
from matching.forms import MatchFilterForm
from matching.services import candidates_for, match_with, ranked_matches
from timetables.models import ClassBlock


class MeView(APIView):
    permission_classes = [IsMember]

    def get(self, request) -> Response:
        return Response(MeSerializer(request.member).data)


class TimetableViewSet(viewsets.ModelViewSet):
    """The member's own classes. Another member's class is a 404."""

    permission_classes = [IsMember]
    serializer_class = ClassBlockSerializer

    def get_queryset(self):
        return ClassBlock.objects.filter(profile=self.request.member)

    def perform_create(self, serializer) -> None:
        serializer.save(profile=self.request.member)


class MatchListView(APIView):
    """Best matches first; takes the same filters as the Matches page."""

    permission_classes = [IsVerifiedMember]

    def get(self, request) -> Response:
        filters = MatchFilterForm(request.query_params).filters()
        return Response(MatchSerializer(ranked_matches(request.member, **filters), many=True).data)


class MatchDetailView(APIView):
    permission_classes = [IsVerifiedMember]

    def get(self, request, pk: int) -> Response:
        other = get_object_or_404(candidates_for(request.member), pk=pk)
        return Response(MatchSerializer(match_with(request.member, other)).data)


# Documentation page and access key -----------------------------------------


@never_cache
def docs(request: HttpRequest) -> HttpResponse:
    """How to use the API, plus the member's own access key when logged in."""
    token = None
    if request.user.is_authenticated:
        token = Token.objects.filter(user=request.user).first()
    return render(request, "api/docs.html", {"token": token})


@profile_required
@require_POST
@transaction.atomic
def new_key(request: HttpRequest) -> HttpResponse:
    """Create an access key; an older one stops working."""
    Token.objects.filter(user=request.user).delete()
    Token.objects.create(user=request.user)
    messages.success(request, "Your new access key is ready.")
    return redirect("api:docs")


@profile_required
@require_POST
def delete_key(request: HttpRequest) -> HttpResponse:
    Token.objects.filter(user=request.user).delete()
    messages.success(request, "Your access key no longer works.")
    return redirect("api:docs")
