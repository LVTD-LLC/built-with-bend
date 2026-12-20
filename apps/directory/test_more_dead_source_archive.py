from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from .models import Project
from .sitemaps import ProjectSitemap

archive = import_module("apps.directory.migrations.0012_archive_more_dead_source_listings")


class MoreDeadSourceArchiveTests(TestCase):
    def setUp(self):
        self.editor = SimpleNamespace(connection=connection)

    def project(self, slug, repository, **overrides):
        return Project.objects.create(
            **{
                "slug": slug,
                "title": slug,
                "description": f"Bend 2 project {slug}.",
                "category": "tools",
                "repository_url": repository,
                "canonical_url": repository,
                "status": Project.Status.PUBLISHED,
                "published_at": datetime(2026, 9, 23, tzinfo=UTC),
                **overrides,
            }
        )

    def all_listings(self):
        return [self.project(slug, repo) for slug, repo in archive.LISTINGS.items()]

    def test_archive_removes_every_listing_from_public_surfaces_and_is_reversible(self):
        listings = self.all_listings()
        sibling = self.project("bend-tty", "https://github.com/example/bend-tty")
        originals = {
            p.pk: {f.attname: getattr(p, f.attname) for f in p._meta.fields} for p in listings
        }

        archive.forwards(apps, self.editor)
        archive.forwards(apps, self.editor)
        index = self.client.get(reverse("directory:index"))
        sitemap_items = list(ProjectSitemap().items())
        for project in listings:
            project.refresh_from_db()
            self.assertEqual(project.status, Project.Status.ARCHIVED)
            for field, value in originals[project.pk].items():
                if field != "status":
                    self.assertEqual(getattr(project, field), value)
            self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 404)
            self.assertNotIn(project, sitemap_items)
            self.assertNotContains(index, f"/projects/{project.slug}/")
        self.assertIn(sibling, sitemap_items)
        self.assertEqual(self.client.get(sibling.get_absolute_url()).status_code, 200)

        archive.backwards(apps, self.editor)
        for project in listings:
            project.refresh_from_db()
            self.assertEqual(project.status, Project.Status.PUBLISHED)
            self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 200)

    def test_repository_comparison_ignores_case_and_trailing_slash(self):
        project = self.project("cloverleaf", "https://github.com/jackstouffer/Bend-Cloverleaf/")
        archive.forwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.ARCHIVED)

    def test_later_curation_blocks_the_whole_batch(self):
        listings = self.all_listings()
        Project.objects.filter(slug="allegedly").update(status=Project.Status.DRAFT)
        for operation in (archive.forwards, archive.backwards):
            with self.assertRaisesMessage(RuntimeError, "allegedly status changed"):
                operation(apps, self.editor)
        for project in listings:
            project.refresh_from_db()
            published = Project.Status.PUBLISHED
            expected = Project.Status.DRAFT if project.slug == "allegedly" else published
            self.assertEqual(project.status, expected)

    def test_changed_identity_is_not_modified(self):
        project = self.project(
            "bend-documentation-lambdasolver2", "https://github.com/lambdasolver2/bend-docs-v2"
        )
        with self.assertRaisesMessage(
            RuntimeError, "bend-documentation-lambdasolver2 identity changed"
        ):
            archive.forwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.PUBLISHED)

    def test_missing_curated_records_are_safe_on_fresh_installs(self):
        archive.forwards(apps, self.editor)
        archive.backwards(apps, self.editor)
        self.assertFalse(Project.objects.exists())
