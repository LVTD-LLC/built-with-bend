import re
from datetime import date

import pytest
from django.urls import reverse

from apps.pages.services import get_blog_post

pytestmark = pytest.mark.django_db

SLUG = "bend-2-http-server"


def test_official_demo_commands_use_one_release_tag():
    body = get_blog_post(SLUG).content
    download = re.search(r"raw\.githubusercontent\.com/bendlang/bend/(v[\d.]+)/demos/", body)
    release = re.search(r"bendlang/bend/releases/tag/(v[\d.]+)", body)
    assert download and release
    # The downloaded demo and the compiler release must match.
    assert download.group(1) == release.group(1) == "v2.0.41"
    assert "`bend 2.0.41`" in body


def test_december_recheck_renders_with_demo_change_anchor(client):
    post = get_blog_post(SLUG)
    assert post.updated_at.date() == date(2026, 12, 15)
    content = client.get(reverse("blog_post", kwargs={"slug": SLUG})).content.decode()
    assert 'href="#demo-changes"' in content
    assert 'id="demo-changes"' in content
    assert "ALL PROOFS CHECK" in content
    assert "SOME PROOFS FAIL" in content
    # Bendo's own pin stays the documented setup.
    assert "still says 2.0.38" in content
