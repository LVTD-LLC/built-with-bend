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
    assert post.updated_at.date() >= date(2026, 12, 15)
    content = client.get(reverse("blog_post", kwargs={"slug": SLUG})).content.decode()
    assert 'href="#demo-changes"' in content
    assert 'id="demo-changes"' in content
    assert "ALL PROOFS CHECK" in content
    assert "SOME PROOFS FAIL" in content
    # Bendo's own pin stays the documented setup.
    assert "still says 2.0.38" in content


def test_catalog_http_section_pins_commits_and_links_listings(client):
    body = get_blog_post(SLUG).content
    # Each checked project is pinned to the commit we built.
    for sha in (
        "aa72be24d9b89b5a1199715a9faea53cd04aed69",
        "a0b0a70bec6f560469d800f928d98889aac7c14c",
        "934dc82436839d5c47bf6f82d0ca7fbde2a8c84b",
    ):
        assert sha in body
    # The README hub name fails on current Bend; the article must not tell readers to use it.
    assert "import ezhttp@0.22.0.0" not in body
    content = client.get(reverse("blog_post", kwargs={"slug": SLUG})).content.decode()
    assert 'id="catalog-http"' in content
    assert 'href="#catalog-http"' in content
    listings = ("/projects/ezhttp/", "/projects/bend-net/", "/projects/bwf-bend-web-framework/")
    for listing in listings:
        assert f'href="{listing}"' in content
    assert 'id="troubleshoot"' in content
    assert 'href="#troubleshoot"' in content
