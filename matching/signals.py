"""Forget cached matches as soon as something they were calculated from changes.

Bulk operations (bulk_create, queryset.update) send no signals: call
matching.cache.clear_campus or clear_all after those.
"""

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from accounts.models import MemberProfile
from matching.cache import clear_campus, clear_member
from matching.models import MatchingPreference, MatchSnapshot
from timetables.models import ClassBlock


@receiver([post_save, post_delete], sender=ClassBlock)
def class_changed(instance: ClassBlock, **kwargs) -> None:
    campus_id = (
        MemberProfile.objects.filter(pk=instance.profile_id)
        .values_list("campus_id", flat=True)
        .first()
    )
    clear_campus(campus_id)


@receiver(post_save, sender=MemberProfile)
def profile_changed(instance: MemberProfile, **kwargs) -> None:
    clear_member(instance.pk)
    clear_campus(instance.campus_id)


@receiver([post_save, post_delete], sender=MatchingPreference)
def preference_changed(instance: MatchingPreference, **kwargs) -> None:
    clear_member(instance.profile_id)
    # New preferences are the member's own choice, not news: start comparing afresh.
    MatchSnapshot.objects.filter(profile_id=instance.profile_id).delete()
