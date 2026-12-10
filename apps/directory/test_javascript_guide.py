import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .editorial import JAVASCRIPT_GUIDE_PROJECTS
from .models import Category, Project

GUIDE_SLUG = "bend-2-javascript"


class JavascriptGuideTests(TestCase):
    def project(self, slug, **overrides):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            description="A Bend 2 project with JavaScript output.",
            canonical_url=f"https://example.com/{slug}",
            **{
                "category": Category.LIBRARY,
                "status": Project.Status.PUBLISHED,
                "published_at": datetime(2026, 11, 1, tzinfo=UTC),
                **overrides,
            },
        )

    def test_curated_slugs_match_the_listings_the_guide_maps(self):
        post = Path(settings.BASE_DIR, "apps/pages/posts", f"{GUIDE_SLUG}.md").read_text()
        linked = set(re.findall(r"/projects/([a-z0-9-]+)/", post))
        self.assertEqual(JAVASCRIPT_GUIDE_PROJECTS, linked)

    def test_mapped_listings_link_to_the_live_guide_after_sources(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        self.assertEqual(self.client.get(guide).status_code, 200)
        for slug in ("bend-emit", "kami-press", "signal-workbench"):
            with self.subTest(slug=slug):
                project = self.project(slug)
                response = self.client.get(project.get_absolute_url())
                self.assertContains(response, f'href="{guide}"', count=1)
                self.assertContains(response, "Calling Bend 2 from JavaScript?")
                self.assertLess(
                    response.content.index(b'class="sources"'),
                    response.content.index(b'id="javascript-guide-heading"'),
                )
        unrelated = self.project("bend-ui")
        self.assertNotContains(self.client.get(unrelated.get_absolute_url()), f'href="{guide}"')

    def test_sitemap_dates_change_only_for_mapped_listings(self):
        mapped = self.project("ot-json1-bend")
        newer = self.project("bend-frp", published_at=datetime(2026, 12, 11, tzinfo=UTC))
        unrelated = self.project("bend-ui")
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = {
            urlsplit(row.find("s:loc", ns).text).path: row.find("s:lastmod", ns).text
            for row in ElementTree.fromstring(response.content).findall("s:url", ns)
            if row.find("s:lastmod", ns) is not None
        }
        for project, expected in (
            (mapped, "2026-12-10"),
            (newer, "2026-12-11"),
            (unrelated, "2026-11-01"),
        ):
            self.assertEqual(urls[project.get_absolute_url()], expected)
