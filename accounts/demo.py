"""Fake demo members for local development (seed step).

Every person here is fictional: names come from Faker (en_CA) with a fixed seed,
so the same members are created on every computer. Only organizations, campuses
and postal areas are real.
"""

import random
from pathlib import Path

import yaml
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from faker import Faker

from accounts.models import MemberProfile
from organizations.models import Organization

DEMO_PASSWORD = "carpool-demo"  # noqa: S105 - development-only demo accounts
TOTAL_MEMBERS = 300
# Downtown neighbours whose demo members may match with each other.
CROSS_ORG_CODES = ("tmu", "uoft")
SEED = 2026
LDU_LETTERS = "ABCEGHJKLMNPRSTVWXYZ"


def demo_email(number: int, domain: str) -> str:
    return f"demo.student{number}@{domain}"


def _campus_fsas() -> dict[tuple[str, str], list[str]]:
    path = Path(settings.BASE_DIR) / "data" / "canadian_universities.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {
        (org["code"], campus["name"]): campus.get("nearby_fsas") or [campus["postal_code"][:3]]
        for org in data["organizations"]
        for campus in org["campuses"]
    }


def seed_demo_members(stdout) -> None:
    """Create about 300 fictional, verified members spread over every organization."""
    user_model = get_user_model()
    orgs = list(
        Organization.objects.filter(is_active=True)
        .prefetch_related("email_domains", "campuses")
        .order_by("code")
    )
    if not orgs:
        stdout.write("  no organizations yet; run the organizations step first")
        return
    Organization.objects.filter(code__in=CROSS_ORG_CODES).update(allow_cross_org=True)
    fake = Faker("en_CA")
    fake.seed_instance(SEED)
    rng = random.Random(SEED)  # noqa: S311 - demo data, not security
    fsas = _campus_fsas()
    password_hash = make_password(DEMO_PASSWORD)
    per_org = TOTAL_MEMBERS // len(orgs)
    extra = TOTAL_MEMBERS - per_org * len(orgs)
    existing = set(
        user_model.objects.filter(username__startswith="demo.student").values_list(
            "username", flat=True
        )
    )

    new_users, plans = [], []
    for index, org in enumerate(sorted(orgs, key=lambda o: o.code != "ontariotech")):
        domains = sorted(d.domain for d in org.email_domains.all())
        campuses = sorted(org.campuses.all(), key=lambda c: c.name)
        if not domains or not campuses:
            continue
        domain = domains[0] if org.code != "ontariotech" else "ontariotechu.net"
        count = per_org + (1 if index < extra else 0)
        for number in range(1, count + 1):
            first, last = fake.first_name(), fake.last_name()
            campus = rng.choice(campuses)
            fsa = rng.choice(fsas.get((org.code, campus.name), [campus.postal_code[:3]]))
            ldu = f"{rng.randint(0, 9)}{rng.choice(LDU_LETTERS)}{rng.randint(0, 9)}"
            role = "both" if number == 1 else rng.choice(["rider", "rider", "driver", "both"])
            email = demo_email(number, domain)
            if email in existing:
                continue
            new_users.append(
                user_model(
                    username=email,
                    email=email,
                    first_name=first,
                    last_name=last,
                    password=password_hash,
                )
            )
            plans.append((email, org, campus, role, f"{fsa} {ldu}"))

    user_model.objects.bulk_create(new_users, batch_size=200)
    users = {u.username: u for u in user_model.objects.filter(username__in=[p[0] for p in plans])}
    MemberProfile.objects.bulk_create(
        [
            MemberProfile(
                user=users[email],
                organization=org,
                campus=campus,
                role=role,
                home_postal_code=postal,
                is_verified=True,
                cross_org=org.code in CROSS_ORG_CODES,
                is_org_admin=email.startswith("demo.student1@"),
            )
            for email, org, campus, role, postal in plans
        ],
        batch_size=200,
    )
    total = MemberProfile.objects.filter(user__username__startswith="demo.student").count()
    stdout.write(
        f"  {len(plans)} demo members created ({total} in total, password: {DEMO_PASSWORD})"
    )


PROGRAMS = [
    ("Software Engineering", "Engineering"),
    ("Mechanical Engineering", "Engineering"),
    ("Computer Science", "Science"),
    ("Biology", "Science"),
    ("Nursing", "Health Sciences"),
    ("Kinesiology", "Health Sciences"),
    ("Business Administration", "Business"),
    ("Economics", "Social Science"),
    ("Psychology", "Social Science"),
    ("Criminology", "Social Science"),
]
HOBBIES = [
    "Hiking",
    "Chess",
    "Basketball",
    "Soccer",
    "Cricket",
    "Photography",
    "Cooking",
    "Gaming",
    "Jazz",
    "Hip-hop",
    "Reading",
    "Running",
    "Cycling",
    "Anime",
    "Podcasts",
    "Badminton",
    "Painting",
    "Coffee",
    "Yoga",
    "Volunteering",
]


def seed_demo_interests(stdout) -> None:
    """Give demo members a program, department and 2-4 hobbies, unless they set them."""
    rng = random.Random(SEED + 1)  # noqa: S311 - demo data, not security
    members = list(
        MemberProfile.objects.filter(
            user__username__startswith="demo.student", program="", hobbies=""
        ).order_by("pk")
    )
    for member in members:
        member.program, member.department = rng.choice(PROGRAMS)
        member.hobbies = ", ".join(rng.sample(HOBBIES, rng.randint(2, 4)))
    MemberProfile.objects.bulk_update(members, ["program", "department", "hobbies"], batch_size=500)
    stdout.write(f"  {len(members)} demo members given interests")
