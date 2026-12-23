import re
from pathlib import Path

import pytest
from django.conf import settings
from django.urls import reverse

from core.version import __version__


def test_version_is_semantic_and_1_0():
    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__)
    assert __version__.startswith("1.")


@pytest.mark.django_db
def test_footer_shows_the_version(client):
    html = client.get(reverse("core:home")).content.decode()
    assert f'<span data-testid="version">Version {__version__}</span>' in html


def test_user_manual_index_links_every_guide():
    manual = Path(settings.BASE_DIR) / "docs" / "user-manual"
    index = (manual / "index.md").read_text(encoding="utf-8")
    for guide in (manual / "features").glob("*.md"):
        assert f"(features/{guide.name})" in index, guide.name
