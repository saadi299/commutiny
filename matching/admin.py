from django.contrib import admin

from matching.models import GeocodeCache, MatchingPreference


@admin.register(GeocodeCache)
class GeocodeCacheAdmin(admin.ModelAdmin):
    list_display = ("postal_code", "lat", "lng", "looked_up_at")
    search_fields = ("postal_code",)


@admin.register(MatchingPreference)
class MatchingPreferenceAdmin(admin.ModelAdmin):
    list_display = ("profile", "max_distance_km", "tolerance_minutes", "min_shared_days")
    raw_id_fields = ("profile",)
    list_select_related = ("profile__user", "profile__organization")
