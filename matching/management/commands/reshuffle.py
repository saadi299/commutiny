"""
Refresh everyone's matches and check that carpools still fit. Run it once a night:

    python manage.py reshuffle

Running it more often is harmless.
"""

from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from accounts.models import MemberProfile
from carpools.models import Carpool
from carpools.services import riders_without_shared_day
from matching import cache
from matching.changes import SHOW_FOR, record_changes
from matching.models import MatchChange
from matching.services import calculate_entries
from timetables.changes import detect_commute_changes
from timetables.models import CommuteChange


class Command(BaseCommand):
    help = "Refresh all matches after timetable changes and check that carpools still fit."

    def handle(self, *args, **options):
        commutes = matches = 0
        members = MemberProfile.objects.filter(is_verified=True, campus__isnull=False)
        for member in members.select_related("organization").iterator():
            commutes += len(detect_commute_changes(member))
            entries = calculate_entries(member)
            cache.store(member.pk, entries)
            matches += record_changes(member, entries)

        carpools = Carpool.objects.select_related("driver__user").prefetch_related(
            "driver__classes", "members__profile__user", "members__profile__classes"
        )
        misfits = sum(len(riders_without_shared_day(c)) for c in carpools)

        too_old = Q(detected_at__lt=timezone.now() - SHOW_FOR)
        MatchChange.objects.filter(too_old).delete()
        CommuteChange.objects.filter(too_old).delete()

        self.stdout.write(
            f"{commutes} commute changes, {matches} match changes, "
            f"{misfits} riders who no longer fit their carpool."
        )
