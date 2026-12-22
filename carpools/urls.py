from django.urls import path

from . import views

app_name = "carpools"

urlpatterns = [
    path("", views.my_carpools, name="list"),
    path("<int:pk>/seats/", views.change_seats, name="seats"),
    path("<int:pk>/leave/", views.leave, name="leave"),
    path("<int:pk>/remove/<int:profile_id>/", views.remove_rider, name="remove_rider"),
    path("<int:pk>/end/", views.end, name="end"),
    path("rate/<int:profile_id>/", views.rate, name="rate"),
    path("requests/", views.inbox, name="inbox"),
    path("requests/<int:pk>/<str:action>/", views.respond, name="respond"),
    path("request/<int:profile_id>/", views.send_request, name="send_request"),
]
