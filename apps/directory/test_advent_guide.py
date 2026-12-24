import re
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

from django.apps import apps
from django.conf import settings
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from .editorial import ADVENT_GUIDE_ADDED_AT, ADVENT_GUIDE_PROJECTS
from .models import Category, Project
from .sitemaps import ProjectSitemap

GUIDE_SLUG = "bend-2-advent-of-code"
BEND_1_LISTING = "advent-of-code-day-12-in-bend"
migration = import_module("apps.directory.migrations.0013_update_aoc_description")


class AdventGuideTests(TestCase):
    def project(self, slug, **overrides):
        return Project.objects.create(
            slug=slug,
            title=slug.title(),
            canonical_url=f"https://example.com/{slug}",
            **{
                "description": "Puzzle solutions.",
                "category": Category.OTHER,
                "status": Project.Status.PUBLISHED,
                "published_at": datetime(2026, 12, 2, tzinfo=UTC),
                **overrides,
            },
        )

    def test_curated_slugs_match_the_bend_2_listings_in_the_guide(self):
        post = Path(settings.BASE_DIR, "apps/pages/posts", f"{GUIDE_SLUG}.md").read_text()
        linked = set(re.findall(r"/projects/([a-z0-9-]+)/", post))
        self.assertEqual(ADVENT_GUIDE_PROJECTS | {BEND_1_LISTING}, linked)

    def test_only_mapped_listings_link_to_the_guide(self):
        guide = reverse("blog_post", kwargs={"slug": GUIDE_SLUG})
        for slug in sorted(ADVENT_GUIDE_PROJECTS):
            with self.subTest(slug=slug):
                project = self.project(slug)
                response = self.client.get(project.get_absolute_url())
                self.assertContains(response, f'href="{guide}"', count=1)
                self.assertEqual(ProjectSitemap().lastmod(project), ADVENT_GUIDE_ADDED_AT)
        bend_1 = self.project(BEND_1_LISTING)
        self.assertNotContains(self.client.get(bend_1.get_absolute_url()), f'href="{guide}"')

    def test_description_update_is_guarded_and_reversible(self):
        project = self.project(
            migration.SLUG,
            repository_url=migration.REPOSITORY,
            description=migration.BEFORE,
        )
        editor = SimpleNamespace(connection=connection)
        for step, expected in (
            (migration.forwards, migration.AFTER),
            (migration.forwards, migration.AFTER),
            (migration.backwards, migration.BEFORE),
        ):
            step(apps, editor)
            project.refresh_from_db()
            self.assertEqual(project.description, expected)
        Project.objects.filter(pk=project.pk).update(description="Edited later.")
        migration.forwards(apps, editor)
        project.refresh_from_db()
        self.assertEqual(project.description, "Edited later.")
