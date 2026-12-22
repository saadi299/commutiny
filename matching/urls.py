from django.urls import path

from . import views

app_name = "matching"

urlpatterns = [
    path("", views.match_list, name="list"),
    path("changes/", views.changes, name="changes"),
    path("preferences/", views.preferences, name="preferences"),
    path("<int:pk>/", views.match_detail, name="detail"),
]
