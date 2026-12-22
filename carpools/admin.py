from django.contrib import admin

from carpools.models import Carpool, CarpoolMember, CarpoolRequest, Rating


@admin.register(CarpoolRequest)
class CarpoolRequestAdmin(admin.ModelAdmin):
    list_display = ("sender", "receiver", "status", "created_at", "responded_at")
    list_filter = ("status", "sender__organization")
    search_fields = ("sender__user__username", "receiver__user__username")
    list_select_related = (
        "sender__user",
        "sender__organization",
        "receiver__user",
        "receiver__organization",
    )


class CarpoolMemberInline(admin.TabularInline):
    model = CarpoolMember
    extra = 0


@admin.register(Carpool)
class CarpoolAdmin(admin.ModelAdmin):
    list_display = ("__str__", "driver", "campus", "seats", "created_at")
    list_filter = ("campus__organization",)
    list_select_related = ("driver__user", "campus")
    inlines = [CarpoolMemberInline]


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("rated", "stars", "rater", "updated_at")
    raw_id_fields = ("rated", "rater")
    list_select_related = (
        "rated__user",
        "rated__organization",
        "rater__user",
        "rater__organization",
    )
