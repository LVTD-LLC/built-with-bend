from datetime import UTC, datetime

from django.test import TestCase
from django.urls import reverse

from .editorial import TLA_GUIDE_ADDED_AT, TLA_GUIDE_PROJECT, TLA_GUIDE_REPOSITORY
from .models import Category, Project
from .sitemaps import ProjectSitemap

GUIDE_SLUG = "bend-2-vs-tla-plus"


class TlaGuideTests(TestCase):
    def project(self, slug, repository_url=TLA_GUIDE_REPOSITORY):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            canonical_url=f"https://example.com/{slug}",
            repository_url=repository_url,
            description="A verification study.",
            category=Category.RESEARCH,
            status=Project.Status.PUBLISHED,
            published_at=datetime(2026, 11, 26, tzinfo=UTC),
        )

    def test_study_listing_shows_our_results_before_the_sources(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        project = self.project(TLA_GUIDE_PROJECT)
        response = self.client.get(project.get_absolute_url())
        self.assertContains(response, f'href="{guide}"', count=1)
        self.assertLess(
            response.content.index(b'id="tla-guide-heading"'),
            response.content.index(b'class="sources"'),
        )
        self.assertEqual(ProjectSitemap().lastmod(project), TLA_GUIDE_ADDED_AT)

    def test_results_stay_off_other_and_repurposed_listings(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        repurposed = self.project(TLA_GUIDE_PROJECT, "https://github.com/example/other")
        other = self.project("metaproof", "https://github.com/example/metaproof")
        for project in (repurposed, other):
            with self.subTest(slug=project.slug):
                response = self.client.get(project.get_absolute_url())
                self.assertNotContains(response, f'href="{guide}"')

    def test_guide_links_back_to_the_study(self):
        response = self.client.get(reverse("blog_post", kwargs={"slug": GUIDE_SLUG}))
        self.assertContains(response, f"/projects/{TLA_GUIDE_PROJECT}/")
