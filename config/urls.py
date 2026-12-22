from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("api/", include("api.urls")),
    path("carpools/", include("carpools.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("matches/", include("matching.urls")),
    path("organizations/", include("organizations.urls")),
    path("safety/", include("safety.urls")),
    path("timetable/", include("timetables.urls")),
    path("", include("core.urls")),
]
