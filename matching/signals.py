"""Forget cached matches as soon as something they were calculated from changes.

Bulk operations (bulk_create, queryset.update) send no signals: call
matching.cache.clear_campus or clear_all after those.
"""

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from accounts.models import MemberProfile
from matching.cache import clear_all, clear_campus, clear_cross_organization, clear_member
from matching.models import MatchingPreference, MatchSnapshot
from organizations.models import Campus, Organization
from timetables.models import ClassBlock


@receiver([post_save, post_delete], sender=ClassBlock)
def class_changed(instance: ClassBlock, **kwargs) -> None:
    campus_id, cross_org = (
        MemberProfile.objects.filter(pk=instance.profile_id)
        .values_list("campus_id", "cross_org")
        .first()
    ) or (None, False)
    clear_campus(campus_id)
    if cross_org:
        clear_cross_organization()


@receiver(post_save, sender=MemberProfile)
def profile_changed(instance: MemberProfile, **kwargs) -> None:
    clear_member(instance.pk)
    clear_campus(instance.campus_id)
    if instance.cross_org:
        clear_cross_organization()


@receiver(post_save, sender=Organization)
@receiver([post_save, post_delete], sender=Campus)
def organization_changed(**kwargs) -> None:
    """Rare changes that decide which organizations can meet."""
    clear_all()


@receiver([post_save, post_delete], sender=MatchingPreference)
def preference_changed(instance: MatchingPreference, **kwargs) -> None:
    clear_member(instance.profile_id)
    # New preferences are the member's own choice, not news: start comparing afresh.
    MatchSnapshot.objects.filter(profile_id=instance.profile_id).delete()
