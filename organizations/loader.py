"""
Load the real list of Canadian universities, their email domains and campuses.

The data lives in data/canadian_universities.yaml. Loading is safe to repeat:
existing rows are updated in place. Both `seed` (development) and
`load_organizations` (production) use this loader.
"""

from decimal import Decimal
from pathlib import Path

import yaml
from django.conf import settings

from organizations.models import Campus, EmailDomain, Organization


def load_canadian_universities(stdout) -> None:
    """Load canadian_universities.yaml and create or update organizations, domains, campuses."""
    yaml_path = Path(settings.BASE_DIR) / "data" / "canadian_universities.yaml"
    if not yaml_path.exists():
        stdout.write(f"  file not found: {yaml_path}")
        return

    with open(yaml_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    for org_data in data.get("organizations", []):
        code = org_data["code"]
        name = org_data["name"]
        province = org_data["province"]

        org, created = Organization.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "province": province,
                "is_active": True,
            },
        )
        status = "created" if created else "updated"
        stdout.write(f"  organization {org.code} ({status})")

        domains_list = org_data.get("domains") or org_data.get("email_domains") or []
        for domain_item in domains_list:
            if isinstance(domain_item, dict):
                domain_str = domain_item.get("domain", "")
            else:
                domain_str = str(domain_item)

            domain_clean = domain_str.strip().lower()
            if not domain_clean:
                continue

            email_domain, d_created = EmailDomain.objects.update_or_create(
                domain=domain_clean,
                defaults={"organization": org},
            )
            d_status = "created" if d_created else "updated"
            stdout.write(f"    domain {email_domain.domain} ({d_status})")

        for campus_data in org_data.get("campuses", []):
            lat = (
                Decimal(str(campus_data["lat"]))
                if campus_data.get("lat") is not None
                else Decimal("0")
            )
            lng = (
                Decimal(str(campus_data["lng"]))
                if campus_data.get("lng") is not None
                else Decimal("0")
            )

            campus, c_created = Campus.objects.update_or_create(
                organization=org,
                name=campus_data["name"],
                defaults={
                    "address": campus_data.get("address", ""),
                    "postal_code": campus_data.get("postal_code", ""),
                    "lat": lat,
                    "lng": lng,
                },
            )
            c_status = "created" if c_created else "updated"
            stdout.write(f"    campus {campus.name} ({c_status})")
