import re
from datetime import UTC, datetime
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .compatibility import compatibility_result
from .editorial import DATABASE_GUIDE_ADDED_AT, DATABASE_GUIDE_REPOSITORIES
from .models import Category, Project
from .sitemaps import ProjectSitemap

GUIDE_SLUG = "bend-2-database"
OTHER_LISTINGS = {"bend-db", "bwf-bend-web-framework", "jaydb2", "stiff"}


class DatabaseGuideTests(TestCase):
    def project(self, slug, repository_url):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            canonical_url=repository_url,
            repository_url=repository_url,
            description="A database library.",
            category=Category.OTHER,
            status=Project.Status.PUBLISHED,
            published_at=datetime(2026, 12, 2, tzinfo=UTC),
        )

    def test_curated_slugs_match_the_listings_in_the_guide(self):
        post = Path(settings.BASE_DIR, "apps/pages/posts", f"{GUIDE_SLUG}.md").read_text()
        linked = set(re.findall(r"/projects/([a-z0-9_-]+)/", post))
        self.assertEqual(set(DATABASE_GUIDE_REPOSITORIES) | OTHER_LISTINGS, linked)

    def test_only_tested_listings_link_to_the_guide(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        for slug, repository_url in DATABASE_GUIDE_REPOSITORIES.items():
            with self.subTest(slug=slug):
                project = self.project(slug, repository_url)
                response = self.client.get(project.get_absolute_url())
                self.assertContains(response, f'href="{guide}"', count=1)
                # A later result for the current Bend release moves the date forward.
                expected = max(DATABASE_GUIDE_ADDED_AT, compatibility_result(project).checked_at)
                self.assertEqual(ProjectSitemap().lastmod(project), expected)
        other = self.project("stiff", "https://github.com/fraylabs/stiff")
        self.assertNotContains(self.client.get(other.get_absolute_url()), f'href="{guide}"')

    def test_repurposed_listing_loses_the_link(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        project = self.project("bendkv", "https://github.com/example/other")
        self.assertNotContains(self.client.get(project.get_absolute_url()), f'href="{guide}"')
        self.assertEqual(ProjectSitemap().lastmod(project), project.published_at)
