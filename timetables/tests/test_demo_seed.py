import re
from collections import Counter

import pytest
from django.core.management import call_command

from accounts.models import MemberProfile
from timetables.demo import course_styles
from timetables.models import ClassBlock


@pytest.fixture
def seeded(settings):
    settings.DEBUG = True
    call_command("seed")
    call_command("seed")  # second run must not add more classes


@pytest.mark.django_db
def test_every_demo_member_has_4_to_10_weekday_classes(seeded):
    per_member = Counter(ClassBlock.objects.values_list("profile_id", flat=True))
    demo = MemberProfile.objects.filter(user__username__startswith="demo.student")
    assert set(per_member) == set(demo.values_list("pk", flat=True))
    assert all(4 <= n <= 10 for n in per_member.values())
    assert not ClassBlock.objects.filter(weekday__gt=4).exists()


@pytest.mark.django_db
def test_no_overlaps_and_valid_campus(seeded):
    for block in ClassBlock.objects.select_related("profile", "campus"):
        assert not block.overlapping().exists()
        assert block.campus.organization_id == block.profile.organization_id
        assert block.start_time.hour >= 8 and block.end_time.hour <= 21


@pytest.mark.django_db
def test_codes_follow_each_organization_style(seeded):
    styles = course_styles()
    for block in ClassBlock.objects.select_related("profile__organization")[:300]:
        style, subjects = styles[block.profile.organization.code]
        pattern = re.escape(style).replace(r"\{SUBJ\}", "(" + "|".join(subjects) + ")")
        pattern = pattern.replace(r"\{NUM\}", r"\d{3,4}")
        assert re.fullmatch(pattern, block.course_code), block.course_code


@pytest.mark.django_db
def test_first_demo_member_shares_several_days_with_classmates(seeded):
    from matching.services import ranked_matches

    member = MemberProfile.objects.get(user__username="demo.student1@ontariotechu.net")
    best = ranked_matches(member)[0]
    assert len(best.shared_days) >= 2
    assert best.score >= 50
