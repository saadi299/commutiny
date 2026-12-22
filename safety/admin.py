from django.contrib import admin

from safety.models import Block, Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("reported", "reason", "status", "reporter", "created_at")
    list_filter = ("status", "reason", "reported__organization")
    raw_id_fields = ("reported", "reporter")
    list_select_related = (
        "reported__user",
        "reported__organization",
        "reporter__user",
        "reporter__organization",
    )


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ("blocker", "blocked", "created_at")
    raw_id_fields = ("blocker", "blocked")
    list_select_related = (
        "blocker__user",
        "blocker__organization",
        "blocked__user",
        "blocked__organization",
    )
