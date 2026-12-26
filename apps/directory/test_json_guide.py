import re
from datetime import UTC, datetime
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .editorial import JSON_GUIDE_ADDED_AT, JSON_GUIDE_PROJECTS
from .models import Category, Project
from .sitemaps import ProjectSitemap

GUIDE_SLUG = "bend-2-json"
OTHER_FORMAT_LISTING = "eztoml"


class JsonGuideTests(TestCase):
    def project(self, slug):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            canonical_url=f"https://example.com/{slug}",
            description="A JSON library.",
            category=Category.OTHER,
            status=Project.Status.PUBLISHED,
            published_at=datetime(2026, 12, 2, tzinfo=UTC),
        )

    def test_curated_slugs_match_the_listings_in_the_guide(self):
        post = Path(settings.BASE_DIR, "apps/pages/posts", f"{GUIDE_SLUG}.md").read_text()
        linked = set(re.findall(r"/projects/([a-z0-9_-]+)/", post))
        self.assertEqual(JSON_GUIDE_PROJECTS | {OTHER_FORMAT_LISTING}, linked)

    def test_only_compared_listings_link_to_the_guide(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        for slug in sorted(JSON_GUIDE_PROJECTS):
            with self.subTest(slug=slug):
                project = self.project(slug)
                response = self.client.get(project.get_absolute_url())
                self.assertContains(response, f'href="{guide}"', count=1)
                self.assertEqual(ProjectSitemap().lastmod(project), JSON_GUIDE_ADDED_AT)
        other = self.project(OTHER_FORMAT_LISTING)
        self.assertNotContains(self.client.get(other.get_absolute_url()), f'href="{guide}"')
