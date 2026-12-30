from datetime import UTC, datetime
from xml.etree import ElementTree

import pytest
from django.test import override_settings
from django.urls import reverse

from apps.pages.indexnow import validate_urls
from apps.pages.services import list_blog_posts

from .categories import CATEGORY_PAGES, listing_url
from .models import Category, Project
from .services import create_project

SITE = "https://builtwithbend.example"
pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def site_url():
    with override_settings(SITE_URL=SITE):
        yield


def build(count=1, category=Category.LIBRARY, **kwargs):
    for number in range(count):
        project = create_project(
            title=f"{category} {number}",
            description="Bend project.",
            publish=True,
            category=category,
            repository_url=f"https://github.com/maker/{category}-{number}",
            **kwargs,
        )
    return project


def canonical(client, url):
    html = client.get(url).content.decode()
    assert html.count('rel="canonical"') == 1
    return html.split('<link rel="canonical" href="')[1].split('"')[0]


@pytest.mark.parametrize("value", CATEGORY_PAGES)
def test_category_page_has_its_own_identity_and_only_its_projects(client, value):
    build(category=value)
    build(category=Category.OTHER)
    page = CATEGORY_PAGES[value]
    response = client.get(f"/category/{value}/")
    html = response.content.decode()
    assert [project.category for project in response.context["page"]] == [value]
    assert f"<title>{page.heading} — Built with Bend</title>" in html
    assert html.count("<h1") == 1
    assert page.description.replace("'", "&#x27;") in html
    assert len(page.description) <= 170
    assert f'property="og:url" content="{SITE}/category/{value}/"' in " ".join(html.split())
    posts = {post.slug for post in list_blog_posts()}
    for slug, text in page.guides:
        assert slug in posts
        assert f'href="{reverse("blog_post", args=[slug])}">{text} →</a>' in html


def test_unknown_and_mixed_categories_have_no_page(client):
    assert client.get("/category/other/").status_code == 404
    assert client.get("/category/missing/").status_code == 404
    assert client.get("/?category=other").status_code == 200


@pytest.mark.parametrize(
    "query,expected",
    [
        ("/category/libraries/", "/category/libraries/"),
        ("/category/libraries/?page=2", "/category/libraries/?page=2"),
        ("/category/libraries/?page=1&utm_source=x", "/category/libraries/"),
        ("/?category=libraries", "/category/libraries/"),
        ("/?category=libraries&page=2", "/category/libraries/?page=2"),
        ("/?ref=lvtd.dev&utm_source=lvtd.dev&category=libraries&page=1", "/category/libraries/"),
        ("/?category=libraries&source=github&page=2", "/category/libraries/"),
        ("/?category=libraries&sort=stars", "/category/libraries/"),
        ("/?source=github&page=2", "/"),
        ("/?ref=lvtd.dev&page=2", "/?page=2"),
    ],
)
def test_canonical_points_at_the_nearest_owned_listing(client, query, expected):
    build(25)
    assert canonical(client, query) == f"{SITE}{expected}"


def test_links_drop_tracking_and_keep_real_filters(client):
    build(25)
    html = client.get("/?ref=lvtd.dev&utm_source=lvtd.dev").content.decode()
    assert "lvtd.dev&amp;" not in html
    assert 'href="/category/libraries/"' in html
    assert 'href="/?page=2"' in html
    second = client.get("/category/libraries/?page=2").content.decode()
    assert 'href="/category/libraries/"' in second
    assert "page=1" not in second
    filtered = client.get("/?category=libraries&source=github&min_stars=0&q=lib&sort=likes")
    assert filtered.context["all_sources_url"] == (
        "/?category=libraries&q=lib&min_stars=0&sort=likes"
    )
    assert filtered.context["clear_search_url"] == (
        "/?category=libraries&source=github&min_stars=0&sort=likes"
    )


def test_listing_url_uses_the_shortest_address():
    assert listing_url() == "/"
    assert listing_url(sort="newest", page=1) == "/"
    assert listing_url(category="games", sort="newest", page=3) == "/category/games/?page=3"
    assert listing_url(category="other") == "/?category=other"
    assert listing_url(category="games", q="a&b") == "/?category=games&q=a%26b"


def test_filter_form_leaves_the_category_path(client):
    build()
    html = " ".join(client.get("/category/libraries/").content.decode().split())
    assert '<form class="catalog-controls" action="/" method="get">' in html
    assert '<input type="hidden" name="category" value="libraries">' in html


def test_sitemap_lists_populated_categories_with_their_latest_publication(client):
    project = build()
    build(category=Category.OTHER)
    published = datetime(2026, 12, 20, tzinfo=UTC)
    Project.objects.filter(pk=project.pk).update(published_at=published)
    root = ElementTree.fromstring(client.get("/sitemap.xml").content)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    entries = {
        node.findtext(f"{ns}loc"): node.findtext(f"{ns}lastmod") for node in root.iter(f"{ns}url")
    }
    categories = {url: date for url, date in entries.items() if "/category/" in url}
    assert categories == {f"{SITE}/category/libraries/": "2026-12-20"}
    validate_urls(SITE, list(entries))


def test_listing_links_to_its_category_page(client):
    build(2)
    project = Project.objects.first()
    assert (
        '<a href="/category/libraries/">Browse all Bend 2 libraries →</a>'
        in client.get(project.get_absolute_url()).content.decode()
    )


def test_category_pageviews_use_the_route_template(client, settings):
    settings.POSTHOG_API_KEY = "phc_test"
    build()
    assert (
        'data-posthog-route="/category/:category/"'
        in client.get("/category/libraries/").content.decode()
    )
