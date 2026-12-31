from datetime import UTC, datetime
from xml.etree import ElementTree

import pytest
from django.urls import reverse

from apps.pages.services import list_blog_posts

from .compatibility import (
    BEND_RELEASED_AT,
    BEND_VERSION,
    COMPATIBILITY_UPDATED_AT,
    RESULTS,
    Status,
)
from .editorial import DATABASE_GUIDE_REPOSITORIES, TESTED_NOTE_REPOSITORIES
from .models import Category, Project

pytestmark = pytest.mark.django_db
PAGE = "/compatibility/"


def publish(result, **fields):
    return Project.objects.create(
        **{
            "slug": result.slug,
            "title": f"Title {result.slug}",
            "description": "A Bend 2 project.",
            "canonical_url": result.repository,
            "repository_url": result.repository,
            "category": Category.TOOL,
            "status": Project.Status.PUBLISHED,
            "published_at": datetime(2026, 11, 1, tzinfo=UTC),
            **fields,
        }
    )


def test_results_are_complete_and_dated():
    posts = {post.slug for post in list_blog_posts()}
    assert len({result.slug for result in RESULTS}) == len(RESULTS)
    for result in RESULTS:
        assert result.finding.endswith("."), result.slug
        assert BEND_RELEASED_AT < result.checked_at <= COMPATIBILITY_UPDATED_AT, result.slug
        assert not result.guide or result.guide in posts, result.slug
    # The page and the longer notes must describe the same repositories.
    known = {**TESTED_NOTE_REPOSITORIES, **DATABASE_GUIDE_REPOSITORIES}
    by_slug = {result.slug: result.repository for result in RESULTS}
    assert {slug: by_slug[slug] for slug in known} == known


def test_page_lists_every_result_once_under_its_status(client):
    for result in RESULTS:
        publish(result)
    response = client.get(PAGE)
    html = response.content.decode()
    assert response.status_code == 200
    assert html.count("<h1") == 1
    assert f"<title>Which Bend 2 Projects Work on Bend {BEND_VERSION}? — Built with Bend" in html
    assert f"We tested {len(RESULTS)} Bend 2 projects on Bend {BEND_VERSION}." in html
    for status in Status:
        section = html.split(f'<h2 id="{status}">')[1].split("</section>")[0]
        expected = [result for result in RESULTS if result.status == status]
        assert section.count("<tr>") == len(expected) + 1
        for result in expected:
            assert html.count(f'href="/projects/{result.slug}/">Title ') == 1
            assert f'href="/projects/{result.slug}/"' in section


def test_archived_and_repurposed_listings_drop_off(client):
    works, partly, edit = (
        next(result for result in RESULTS if result.status == status)
        for status in (Status.WORKS, Status.PARTLY, Status.EDIT)
    )
    publish(works)
    publish(partly, status=Project.Status.ARCHIVED)
    moved = publish(edit, repository_url="https://github.com/example/other")
    html = client.get(PAGE).content.decode()
    assert "We tested 1 Bend 2 projects" in html
    assert f"/projects/{partly.slug}/" not in html
    assert f'href="{moved.get_absolute_url()}"' not in html
    assert f'id="{Status.EDIT}"' not in html
    assert "compatibility-line" not in client.get(moved.get_absolute_url()).content.decode()


def test_listing_shows_its_result_and_links_to_the_page(client):
    result = next(result for result in RESULTS if result.status == Status.PARTLY)
    html = client.get(publish(result).get_absolute_url()).content.decode()
    assert html.count("compatibility-line") == 1
    assert f'<a href="{PAGE}#partly">Works in part</a>' in html


def test_the_directory_categories_footer_and_agents_can_find_it(client, settings):
    settings.SITE_URL = "https://builtwithbend.example"
    publish(RESULTS[0])
    link = f'href="{PAGE}"'
    footer_only = client.get("/submit/").content.decode()
    assert footer_only.count(link) == 1
    for path in ("/", "/category/tools/"):
        assert client.get(path).content.decode().count(link) == 2, path
    assert f"](https://builtwithbend.example{PAGE})" in client.get("/llms.txt").content.decode()


def test_sitemap_dates_the_page_and_tested_listings(client):
    result = max(RESULTS, key=lambda result: result.checked_at)
    publish(result)
    root = ElementTree.fromstring(client.get(reverse("directory:sitemap")).content)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    dates = {
        node.findtext(f"{ns}loc").split("/", 3)[3]: node.findtext(f"{ns}lastmod")
        for node in root.iter(f"{ns}url")
    }
    assert dates["compatibility/"] == f"{COMPATIBILITY_UPDATED_AT:%Y-%m-%d}"
    assert dates[f"projects/{result.slug}/"] == f"{result.checked_at:%Y-%m-%d}"
    assert dates["submit/"] is None


def test_pageviews_use_the_route(client, settings):
    settings.POSTHOG_API_KEY = "phc_test"
    assert 'data-posthog-route="/compatibility/"' in client.get(PAGE).content.decode()
