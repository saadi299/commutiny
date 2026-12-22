from django.urls import include, path
from rest_framework.routers import SimpleRouter

from . import views

app_name = "api"

router = SimpleRouter()
router.register("timetable", views.TimetableViewSet, basename="timetable")

urlpatterns = [
    path("", views.docs, name="docs"),
    path("key/new/", views.new_key, name="new_key"),
    path("key/delete/", views.delete_key, name="delete_key"),
    path("v1/me/", views.MeView.as_view(), name="me"),
    path("v1/matches/", views.MatchListView.as_view(), name="matches"),
    path("v1/matches/<int:pk>/", views.MatchDetailView.as_view(), name="match"),
    path("v1/", include(router.urls)),
]
