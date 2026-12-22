from django.urls import path

from . import views

app_name = "safety"

urlpatterns = [
    path("blocked/", views.blocked, name="blocked"),
    path("report/<int:pk>/", views.report, name="report"),
    path("block/<int:pk>/", views.block, name="block"),
    path("unblock/<int:pk>/", views.unblock, name="unblock"),
]
