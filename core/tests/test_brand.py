import re
from pathlib import Path

import pytest
from django.conf import settings
from django.core import mail
from django.urls import reverse

from accounts.tests.factories import make_member, make_org


def test_old_name_is_gone_from_code_and_templates():
    old = re.compile("carpool" + "campus", re.IGNORECASE)
    root = Path(settings.BASE_DIR)
    apps = [p.parent for p in root.glob("*/apps.py")]
    files = [f for d in [*apps, root / "templates", root / "config"] for f in d.rglob("*")]
    texts = [f for f in files if f.suffix in {".py", ".html", ".txt", ".js"}]
    assert len(texts) > 100
    assert [str(f) for f in texts if old.search(f.read_text(encoding="utf-8"))] == []


@pytest.mark.django_db
def test_emails_use_the_name(client):
    me = make_member(make_org("uoft"), "me", verified=False)
    client.post(reverse("accounts:password_reset"), {"email": me.user.email})
    client.force_login(me.user)
    client.post(reverse("accounts:verify_resend"))
    assert [m.subject for m in mail.outbox] == [
        "Reset your Commutiny password",
        "Confirm your Commutiny email",
    ]
