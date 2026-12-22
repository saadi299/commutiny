from django.urls import path

from . import views

app_name = "matching"

urlpatterns = [
    path("", views.match_list, name="list"),
    path("preferences/", views.preferences, name="preferences"),
    path("<int:pk>/", views.match_detail, name="detail"),
]
