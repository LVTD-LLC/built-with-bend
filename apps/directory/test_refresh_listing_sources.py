from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from .editorial import (
    SOURCES_REFRESHED_AT,
    SOURCES_REFRESHED_PROJECTS,
    VERIFICATION_GUIDE_PROJECTS,
)
from .models import Project, SourceLink
from .sitemaps import ProjectSitemap

migration = import_module("apps.directory.migrations.0014_refresh_listing_sources")
EDITOR = SimpleNamespace(connection=connection)


class RefreshListingSourcesTests(TestCase):
    def listing(self, slug, **overrides):
        pairs = migration.LINKS.get(slug, ())
        project = Project.objects.create(
            slug=slug,
            canonical_url=f"https://example.com/{slug}",
            status=Project.Status.PUBLISHED,
            published_at=datetime(2026, 11, 1, tzinfo=UTC),
            **{
                "title": migration.TITLES.get(slug, (slug,))[0],
                "description": migration.DESCRIPTIONS.get(slug, ("A Bend project.",))[0],
                "repository_url": migration.ARCHIVE.get(slug, pairs[0][0] if pairs else ""),
                **overrides,
            },
        )
        for before, _ in pairs:
            SourceLink.objects.create(project=project, url=before, kind="github")
        return project

    def urls(self, project):
        return set(project.sources.values_list("url", flat=True))

    def test_every_listing_moves_forward_and_back(self):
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
                    pairs = migration.LINKS[slug]
                    self.assertEqual(self.urls(project), {pair[side] for pair in pairs})
                    self.assertEqual(project.repository_url, pairs[0][side])
                    if slug in migration.TITLES:
                        self.assertEqual(project.title, migration.TITLES[slug][side])
                    if slug in migration.DESCRIPTIONS:
                        self.assertEqual(project.description, migration.DESCRIPTIONS[slug][side])

    def test_windows_line_endings_still_match(self):
        before, after = migration.DESCRIPTIONS["bend-tar"]
        project = self.listing("bend-tar", description=before.replace("\n", "\r\n"))
        migration.forwards(apps, EDITOR)
        project.refresh_from_db()
        self.assertEqual(project.description, after)

    def test_later_edits_are_left_alone(self):
        project = self.listing("jonlib", title="Edited", description="Edited later.")
        project.sources.all().delete()
        SourceLink.objects.create(project=project, url="https://example.com/new", kind="website")
        migration.forwards(apps, EDITOR)
        project.refresh_from_db()
        self.assertEqual(project.description, "Edited later.")
        self.assertEqual(self.urls(project), {"https://example.com/new"})

    def test_listings_without_bend_are_archived_and_restorable(self):
        projects = [self.listing(slug) for slug in migration.ARCHIVE]
        for step, status, code in (
            (migration.forwards, Project.Status.ARCHIVED, 404),
            (migration.forwards, Project.Status.ARCHIVED, 404),
            (migration.backwards, Project.Status.PUBLISHED, 200),
        ):
            step(apps, EDITOR)
            for project in projects:
                project.refresh_from_db()
                self.assertEqual(project.status, status)
                self.assertEqual(self.client.get(project.get_absolute_url()).status_code, code)

    def test_archive_stops_when_a_listing_changed_identity(self):
        self.listing("reflex", repository_url="https://github.com/someone/else")
        with self.assertRaisesMessage(RuntimeError, "identity changed"):
            migration.forwards(apps, EDITOR)

    def test_sitemap_dates_cover_exactly_the_refreshed_listings(self):
        self.assertEqual(
            SOURCES_REFRESHED_PROJECTS, set(migration.LINKS) - VERIFICATION_GUIDE_PROJECTS
        )
        project = self.listing("bend-libm")
        self.assertEqual(ProjectSitemap().lastmod(project), SOURCES_REFRESHED_AT)
