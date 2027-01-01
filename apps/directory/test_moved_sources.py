from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from .editorial import MOVED_SOURCES_CORRECTED_AT, MOVED_SOURCES_PROJECTS
from .models import Project, SourceLink
from .sitemaps import ProjectSitemap

migration = import_module("apps.directory.migrations.0018_correct_moved_sources")
EDITOR = SimpleNamespace(connection=connection)
OLD_TEXT = "A graphics library.\r\n\r\nNo longer developed. " + migration.JONLIB_TEXT[0]


class MovedSourcesTests(TestCase):
    def listing(self, slug, **overrides):
        pairs = migration.LINKS.get(slug, ())
        project = Project.objects.create(
            **{
                "slug": slug,
                "title": slug,
                "description": OLD_TEXT if slug == "jonlib" else "A Bend 2 project.",
                "canonical_url": f"https://example.com/{slug}",
                "repository_url": migration.ARCHIVE.get(slug, pairs[0][0] if pairs else ""),
                "status": Project.Status.PUBLISHED,
                "published_at": datetime(2026, 11, 1, tzinfo=UTC),
                **overrides,
            }
        )
        for before, _ in pairs:
            SourceLink.objects.create(project=project, url=before, kind="github")
        return project

    def test_links_and_text_move_forward_and_back(self):
        listings = {slug: self.listing(slug) for slug in migration.LINKS}
        for step, side in (
            (migration.forwards, 1),
            (migration.forwards, 1),
            (migration.backwards, 0),
        ):
            step(apps, EDITOR)
            for slug, project in listings.items():
                with self.subTest(slug=slug, side=side):
                    project.refresh_from_db()
                    self.assertEqual(
                        set(project.sources.values_list("url", flat=True)),
                        {pair[side] for pair in migration.LINKS[slug]},
                    )
            self.assertIn(migration.JONLIB_TEXT[side], listings["jonlib"].description)
            self.assertEqual(listings["jonlib"].repository_url, migration.LINKS["jonlib"][0][side])

    def test_later_edits_are_left_alone(self):
        project = self.listing("jonlib", description="Edited later.")
        migration.forwards(apps, EDITOR)
        project.refresh_from_db()
        self.assertEqual(project.description, "Edited later.")

    def test_projects_without_bend_are_archived_and_restorable(self):
        projects = [self.listing(slug) for slug in migration.ARCHIVE]
        for step, code in ((migration.forwards, 404), (migration.backwards, 200)):
            step(apps, EDITOR)
            for project in projects:
                self.assertEqual(self.client.get(project.get_absolute_url()).status_code, code)

    def test_changed_identity_or_status_blocks_archiving(self):
        first = self.listing("gaudium")
        second = self.listing("ibeatkids-reconstruction-backend", status=Project.Status.DRAFT)
        with self.assertRaisesMessage(RuntimeError, "status changed"):
            migration.forwards(apps, EDITOR)
        first.refresh_from_db()
        self.assertEqual(first.status, Project.Status.PUBLISHED)
        Project.objects.filter(pk=second.pk).update(
            status=Project.Status.PUBLISHED, repository_url="https://github.com/example/new"
        )
        with self.assertRaisesMessage(RuntimeError, "identity changed"):
            migration.forwards(apps, EDITOR)

    def test_sitemap_dates_follow_the_correction(self):
        self.assertEqual(MOVED_SOURCES_PROJECTS, set(migration.LINKS))
        for slug in MOVED_SOURCES_PROJECTS:
            self.assertEqual(
                ProjectSitemap().lastmod(self.listing(slug)), MOVED_SOURCES_CORRECTED_AT
            )
