import json
import re
from html import escape

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sitemaps.views import sitemap as sitemap_view
from django.core.checks import run_checks
from django.urls import reverse

from apps.pages.services import (
    BLOG_DEFAULT_IMAGE_URL,
    GUIDE_GROUPS,
    get_blog_post,
    list_blog_posts,
    scrollable_tables,
)
from built_with_bend.sitemaps import BlogSitemap, sitemaps

pytestmark = pytest.mark.django_db


@pytest.fixture
def blog_posts_dir(tmp_path, settings):
    settings.BLOG_POSTS_DIR = tmp_path
    settings.SITE_URL = "https://canonical.example"
    return tmp_path


def write_post(blog_posts_dir, slug, frontmatter, body):
    fields = "\n".join(f"{key}: {value}" for key, value in frontmatter.items())
    path = blog_posts_dir / f"{slug}.md"
    path.write_text(f"---\n{fields}\n---\n\n{body}\n", encoding="utf-8")
    return path


def test_blog_index_renders_empty_state(client, blog_posts_dir):
    response = client.get(reverse("blog_posts"))

    assert response.status_code == 200
    content = response.content.decode()
    assert content.count('name="description"') == 1
    assert "No blog posts available at the moment." in content
    assert 'href="https://canonical.example/blog/"' in content
    escaped_default_image_url = escape(
        "https://canonical.example" + BLOG_DEFAULT_IMAGE_URL, quote=True
    )
    assert f'property="og:image" content="{escaped_default_image_url}"' in content
    assert 'name="twitter:card" content="summary_large_image"' in content
    assert f'name="twitter:image" content="{escaped_default_image_url}"' in content


def test_blog_index_groups_every_checked_in_guide_once(client, settings):
    settings.SITE_URL = "https://builtwithbend.com"
    content = client.get(reverse("blog_posts")).content.decode()

    assert "<title>Bend 2 tutorials and guides — Built with Bend</title>" in content
    assert 'property="og:title" content="Bend 2 tutorials and guides"' in content
    assert content.count("<h1") == 1
    slugs = [slug for group in GUIDE_GROUPS for slug in group.slugs]
    assert len(slugs) == len(set(slugs))
    assert set(slugs) <= {post.slug for post in list_blog_posts()}
    for post in list_blog_posts():
        assert content.count(f'href="{post.get_absolute_url()}"') == 1
    for group in GUIDE_GROUPS:
        assert f'href="#{group.anchor}"' in content
        assert f'<section id="{group.anchor}"' in content


def test_blog_index_shows_an_ungrouped_post_first(client, blog_posts_dir):
    for slug, title in (("bend-2-game", "Grouped guide"), ("brand-new", "Brand new guide")):
        write_post(
            blog_posts_dir,
            slug,
            {"title": title, "description": "Summary.", "published_at": "2026-12-23"},
            "Body.",
        )
    content = client.get(reverse("blog_posts")).content.decode()

    assert content.index("Brand new guide</h3>") < content.index("Grouped guide</h3>")
    assert '<section id="latest"' in content
    assert '<section id="proofs"' not in content


def test_homepage_guide_link_resolves_without_changing_filtered_discovery(client):
    guide_url = reverse("blog_post", kwargs={"slug": "bend-programming-language"})
    homepage = client.get("/").content.decode()
    assert f'href="{guide_url}"' in homepage
    assert 'href="https://bend-lang.com/"' in homepage
    assert client.get(guide_url).status_code == 200
    for query in ("?source=github", "?q=example", "?sort=stars"):
        assert 'class="guide-link"' not in client.get("/" + query).content.decode()


@pytest.mark.parametrize(
    "slug,published_at,discovery_slug",
    [
        ("bend-2-editor-tools", "2026-10-11", "bend-programming-language"),
        ("bend-2-package-imports", "2026-10-18", "bend-2-editor-tools"),
        ("bend-2-javascript", "2026-12-09", "bend-2-cpu-parallelism"),
        ("bend-2-custom-effects", "2026-12-16", "bend-2-javascript"),
        ("bend-2-game", "2026-12-23", "bendoom-random-table"),
        ("bend-2-game", "2026-12-23", "bend-2-javascript"),
        ("bend-2-advent-of-code", "2026-12-24", "bend-2-file-io"),
        ("bend-2-advent-of-code", "2026-12-24", "bend-2-map-lookup"),
        ("bend-2-vs-tla-plus", "2026-12-27", "bend-2-formal-verification"),
        ("bend-2-vs-tla-plus", "2026-12-27", "bend-2-proof-workflow"),
        ("bend-2-json", "2026-12-26", "bend-2-file-io"),
        ("bend-2-json", "2026-12-26", "bend-2-http-server"),
        ("bend-2-command-line-tool", "2026-12-29", "bend-2-file-io"),
        ("bend-2-command-line-tool", "2026-12-29", "bend-2-json"),
        ("bend-2-database", "2026-12-30", "bend-2-file-io"),
        ("bend-2-database", "2026-12-30", "bend-2-json"),
        ("bend-2-database", "2026-12-30", "bend-2-map-lookup"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-programming-language"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-cpu-parallelism"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-http-server"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-file-io"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-proof-workflow"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-custom-effects"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-javascript"),
        ("bend-1-vs-bend-2", "2026-12-17", "bend-2-package-imports"),
    ],
)
def test_checked_in_guide_has_metadata_discovery_and_sitemap_entry(
    client, settings, slug, published_at, discovery_slug
):
    settings.SITE_URL = "https://builtwithbend.com"
    post = get_blog_post(slug)
    url = reverse("blog_post", kwargs={"slug": post.slug})
    response = client.get(url)

    assert url == f"/blog/{slug}"
    assert response.status_code == 200
    content = response.content.decode()
    assert f"<title>{post.title} | Built with Bend Blog</title>" in content
    assert content.count('name="description"') == 1
    assert f'content="{escape(post.description, quote=True)}"' in content
    assert f'<link rel="canonical" href="https://builtwithbend.com{url}" />' in content
    assert 'content="index, follow"' in content

    schema = json.loads(post_schema_json(post))
    assert schema["@type"] == "BlogPosting"
    assert schema["url"] == f"https://builtwithbend.com{url}"
    assert schema["datePublished"] == f"{published_at}T00:00:00+00:00"

    related_url = reverse("blog_post", kwargs={"slug": discovery_slug})
    for discovery_url in (reverse("blog_posts"), related_url):
        assert f'href="{url}"' in client.get(discovery_url).content.decode()

    sitemap = BlogSitemap()
    sitemap_post = next(item for item in sitemap.items() if item.slug == post.slug)
    assert sitemap.location(sitemap_post) == url
    assert sitemap.lastmod(sitemap_post) == post.updated_at

    if slug == "bend-2-package-imports":
        schemas = [
            json.loads(value)
            for value in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', content, re.DOTALL
            )
        ]
        howto = next(item for item in schemas if item.get("@type") == "HowTo")
        assert howto["name"] == post.title
        assert len(howto["step"]) >= 2
        for step in howto["step"]:
            assert step["@type"] == "HowToStep"
            assert step["text"].strip()
            assert step["name"].strip()
            assert step["url"].startswith(f"https://builtwithbend.com{url}#")
            anchor = step["url"].split("#", 1)[1]
            assert f'id="{anchor}"' in content


def test_blog_post_renders_markdown_and_frontmatter_metadata(client, blog_posts_dir):
    write_post(
        blog_posts_dir,
        "agent-managed-workflows",
        {
            "title": "Agent-managed workflows",
            "description": "How AI agents keep the app current.",
            "published_at": "2026-07-03",
            "updated_at": "2026-07-04",
            "author": "Ada Lovelace",
            "keywords": "[Django, SaaS]",
            "topics": "[agent workflows, deployments]",
            "image": "/static/blog/agent-managed-workflows.png",
            "image_alt": "Agent workflow dashboard",
        },
        "## Why agents need it\n\nAgents need **stable files** for posts.",
    )

    response = client.get(reverse("blog_post", kwargs={"slug": "agent-managed-workflows"}))

    assert response.status_code == 200
    content = response.content.decode()
    assert "<title>Agent-managed workflows | Built with Bend Blog</title>" in content
    assert content.count('name="description"') == 1
    assert 'content="How AI agents keep the app current."' in content
    assert (
        '<link rel="canonical" href="https://canonical.example/blog/agent-managed-workflows" />'
        in content
    )
    assert "<h2>Why agents need it</h2>" in content
    assert "<strong>stable files</strong>" in content
    assert 'property="article:published_time"' in content
    assert 'content="2026-07-03T00:00:00+00:00"' in content
    assert (
        'property="og:image" content="https://canonical.example/static/blog/agent-managed-workflows.png"'
        in content
    )
    assert "Agent workflow dashboard" in content
    assert '"@type": "BlogPosting"' in content
    assert '"datePublished": "2026-07-03T00:00:00+00:00"' in content


def test_blog_posts_are_sorted_by_publication_date(blog_posts_dir):
    write_post(
        blog_posts_dir,
        "older-post",
        {
            "title": "Older post",
            "description": "Older description.",
            "published_at": "2026-07-01",
        },
        "Older body.",
    )
    write_post(
        blog_posts_dir,
        "newer-post",
        {
            "title": "Newer post",
            "description": "Newer description.",
            "published_at": "2026-07-03",
        },
        "Newer body.",
    )

    assert [post.slug for post in list_blog_posts()] == ["newer-post", "older-post"]


def test_blog_post_absolute_url_uses_django_method_convention(blog_posts_dir):
    write_post(
        blog_posts_dir,
        "method-post",
        {
            "title": "Method post",
            "description": "Method description.",
            "published_at": "2026-07-03",
        },
        "Method body.",
    )

    post = get_blog_post("method-post")

    assert post.get_absolute_url() == "/blog/method-post"


def test_blog_index_skips_invalid_markdown_files(client, blog_posts_dir, caplog):
    write_post(
        blog_posts_dir,
        "valid-post",
        {
            "title": "Valid post",
            "description": "Valid description.",
            "published_at": "2026-07-03",
        },
        "Valid body.",
    )
    (blog_posts_dir / "invalid-post.md").write_text(
        "---\ntitle: Missing description\npublished_at: 2026-07-03\n---\n\nInvalid body.\n",
        encoding="utf-8",
    )

    with caplog.at_level("WARNING", logger="apps.pages.services"):
        response = client.get(reverse("blog_posts"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Valid post" in content
    assert "Invalid body" not in content
    record = next(record for record in caplog.records if record.name == "apps.pages.services")
    assert record.getMessage() == "blog.post.load.completed"
    assert getattr(record, "event.name") == "blog.post.load.completed"
    assert record.post_slug == "invalid-post"
    assert record.outcome == "failure"
    assert getattr(record, "error.type") == "BlogPostValidationError"


def test_blog_post_404s_when_markdown_file_is_missing(client, blog_posts_dir):
    response = client.get(reverse("blog_post", kwargs={"slug": "missing-post"}))

    assert response.status_code == 404


def test_blog_post_404s_when_frontmatter_is_invalid(client, blog_posts_dir):
    (blog_posts_dir / "invalid-post.md").write_text(
        "---\n"
        "title: Invalid post\n"
        "description: Invalid description.\n"
        "published_at: not-a-date\n"
        "---\n\n"
        "Body.\n",
        encoding="utf-8",
    )

    response = client.get(reverse("blog_post", kwargs={"slug": "invalid-post"}))

    assert response.status_code == 404


def test_blog_frontmatter_check_reports_missing_seo_fields(blog_posts_dir):
    (blog_posts_dir / "missing-description.md").write_text(
        "---\ntitle: Missing description\npublished_at: 2026-07-03\n---\n\nBody.\n",
        encoding="utf-8",
    )

    errors = [error for error in run_checks() if error.id == "blog.E001"]

    assert len(errors) == 1
    assert "missing required frontmatter: description" in errors[0].msg


@pytest.mark.parametrize(
    "metadata,eligible",
    [
        ({}, True),
        ({"robots": "NOINDEX, follow"}, False),
        ({"robots": "none"}, False),
        ({"canonical_url": "https://other.example/original"}, False),
    ],
)
def test_blog_sitemap_uses_markdown_posts(blog_posts_dir, metadata, eligible):
    write_post(
        blog_posts_dir,
        "sitemap-post",
        {
            "title": "Sitemap post",
            "description": "Sitemap description.",
            "published_at": "2026-07-03",
            "updated_at": "2026-07-04",
            **metadata,
        },
        "Sitemap body.",
    )

    sitemap = BlogSitemap()
    if not eligible:
        assert sitemap.items() == []
        return
    post = sitemap.items()[0]

    assert sitemap.location(post) == "/blog/sitemap-post"
    assert sitemap.lastmod(post).isoformat() == "2026-07-04T00:00:00+00:00"


def test_blog_sitemap_uses_site_url_and_last_modified_header(rf, blog_posts_dir):
    write_post(
        blog_posts_dir,
        "sitemap-post",
        {
            "title": "Sitemap post",
            "description": "Sitemap description.",
            "published_at": "2026-07-03",
            "updated_at": "2026-07-04",
        },
        "Sitemap body.",
    )

    request = rf.get("/sitemap.xml")
    request.user = AnonymousUser()

    response = sitemap_view(request, {"blog": sitemaps["blog"]})
    response.render()

    assert response.status_code == 200
    assert response.headers["Last-Modified"]
    assert b"https://canonical.example/blog/sitemap-post" in response.content


def test_blog_post_schema_uses_checked_in_markdown_content(blog_posts_dir):
    write_post(
        blog_posts_dir,
        "schema-post",
        {
            "title": "Schema post",
            "description": "Schema description.",
            "published_at": "2026-07-03",
        },
        "The article body comes from markdown.",
    )

    post = get_blog_post("schema-post")
    schema = json.loads(post_schema_json(post))

    assert schema["headline"] == "Schema post"
    assert schema["url"] == "https://canonical.example/blog/schema-post"
    assert schema["articleBody"] == "The article body comes from markdown."


def post_schema_json(post):
    from apps.pages.services import blog_post_schema, json_ld

    return json_ld(blog_post_schema(post))


def test_intro_guide_title_and_description_name_bend_2_and_first_steps(client):
    response = client.get(reverse("blog_post", kwargs={"slug": "bend-programming-language"}))
    content = response.content.decode()
    title = "Bend 2 Programming Language: What It Is, First Steps, 5 Projects"
    description = (
        "Bend 2 pairs Python-like syntax with dependent types and proofs. See what it is, "
        "try it in a browser, check your install, then study 5 real projects."
    )
    assert response.status_code == 200
    assert f"<title>{title} | Built with Bend Blog</title>" in content
    assert f'content="{description}"' in content
    assert len(description) <= 155


def test_blog_article_turns_off_typography_backticks(client, blog_posts_dir):
    write_post(
        blog_posts_dir,
        "inline-code",
        {
            "title": "Inline code",
            "description": "Code in a sentence.",
            "published_at": "2026-12-24",
        },
        "Run `bend day.bend` now.",
    )

    content = client.get(reverse("blog_post", args=["inline-code"])).content.decode()

    assert "<code>bend day.bend</code>" in content
    article_class = re.search(r'data-article-body\s+class="([^"]*)"', content)[1].split()
    assert "prose-code:before:content-none" in article_class
    assert "prose-code:after:content-none" in article_class


def test_article_tables_scroll_on_their_own_and_code_samples_stay_untouched():
    html = scrollable_tables("<table><tr><td>a</td></tr></table><pre>&lt;table&gt;</pre>")

    assert html.count('<div class="blog-table"') == html.count("</table></div>") == 1
    assert "<pre>&lt;table&gt;</pre>" in html
