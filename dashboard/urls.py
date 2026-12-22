from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("members/", views.member_list, name="members"),
    path("campuses/", views.campus_list, name="campuses"),
    path("campuses/add/", views.campus_edit, name="campus_add"),
    path("campuses/<int:pk>/", views.campus_edit, name="campus_edit"),
    path("campuses/<int:pk>/delete/", views.campus_delete, name="campus_delete"),
    path("cross-organization/", views.cross_org, name="cross_org"),
    path("reports/", views.report_list, name="reports"),
    path("reports/<int:pk>/review/", views.report_review, name="report_review"),
]
