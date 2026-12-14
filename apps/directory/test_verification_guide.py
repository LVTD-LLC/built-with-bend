import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .editorial import VERIFICATION_GUIDE_PROJECTS
from .models import Category, Project

GUIDE_SLUG = "bend-2-formal-verification"


class VerificationGuideTests(TestCase):
    def project(self, slug, **overrides):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            description="A Bend 2 verification project.",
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
        self.assertEqual(VERIFICATION_GUIDE_PROJECTS, linked)

    def test_mapped_listings_link_to_the_live_guide_after_sources(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        self.assertEqual(self.client.get(guide).status_code, 200)
        for slug in ("learn-formal-verification-tla-and-bend-2", "bean", "proofguard"):
            with self.subTest(slug=slug):
                project = self.project(slug)
                response = self.client.get(project.get_absolute_url())
                self.assertContains(response, f'href="{guide}"', count=1)
                self.assertContains(response, "Comparing Bend 2 verification projects?")
                self.assertLess(
                    response.content.index(b'class="sources"'),
                    response.content.index(b'id="verification-guide-heading"'),
                )
        unrelated = self.project("bend-ui")
        self.assertNotContains(self.client.get(unrelated.get_absolute_url()), f'href="{guide}"')

    def test_sitemap_dates_change_only_for_mapped_listings(self):
        mapped = self.project("metaproof")
        newer = self.project("bean", published_at=datetime(2026, 12, 9, tzinfo=UTC))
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
            (mapped, "2026-12-08"),
            (newer, "2026-12-09"),
            (unrelated, "2026-11-01"),
        ):
            self.assertEqual(urls[project.get_absolute_url()], expected)

    def test_bend_orm_addition_has_its_own_date_and_count(self):
        self.assertIn("bend-orm", VERIFICATION_GUIDE_PROJECTS)
        orm = self.project("bend-orm", published_at=datetime(2026, 12, 13, tzinfo=UTC))
        response = self.client.get(orm.get_absolute_url())
        self.assertContains(
            response, f"one of {len(VERIFICATION_GUIDE_PROJECTS)} in our formal-verification guide"
        )
        self.assertContains(response, "checked bend-orm on Bend 2.0.41 on December 14")
        sitemap = self.client.get("/sitemap.xml").content.decode()
        self.assertRegex(
            sitemap,
            rf"<loc>[^<]*{re.escape(orm.get_absolute_url())}</loc><lastmod>2026-12-14</lastmod>",
        )

    def test_guide_dates_the_bend_orm_check_and_keeps_the_original_batch(self):
        post = Path(settings.BASE_DIR, "apps/pages/posts", f"{GUIDE_SLUG}.md").read_text()
        self.assertIn("updated_at: 2026-12-14", post)
        self.assertIn("ea65bba42cb3fbdc77e74b0739d2b3cc750cc219", post)
        self.assertIn("15 files passed both `--check-only` and `--verdict` on Bend 2.0.40", post)
