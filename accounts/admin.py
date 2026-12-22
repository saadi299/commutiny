from django.contrib import admin

from accounts.models import MemberProfile


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "campus",
        "role",
        "is_verified",
        "is_org_admin",
        "created_at",
    )
    list_filter = ("organization", "role", "is_verified", "is_org_admin")
    search_fields = ("user__username", "user__email")
    list_select_related = ("user", "organization", "campus")
    autocomplete_fields = ()
