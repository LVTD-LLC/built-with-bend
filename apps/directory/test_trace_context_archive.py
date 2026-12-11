from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from .models import Project
from .sitemaps import ProjectSitemap

archive = import_module("apps.directory.migrations.0009_archive_bend_trace_context")


class TraceContextArchiveTests(TestCase):
    def setUp(self):
        self.editor = SimpleNamespace(connection=connection)

    def project(self, **overrides):
        return Project.objects.create(
            **{
                "slug": archive.SLUG,
                "title": "Bend Trace Context",
                "description": "Development-stage Bend 2 package for W3C Trace Context.",
                "category": "libraries",
                "repository_url": archive.REPOSITORY,
                "canonical_url": archive.REPOSITORY,
                "status": Project.Status.PUBLISHED,
                "published_at": datetime(2026, 9, 23, tzinfo=UTC),
                **overrides,
            }
        )

    def test_archive_removes_listing_from_public_surfaces_and_is_reversible(self):
        project = self.project()
        sibling = self.project(
            slug="bend-tty",
            title="bend-tty",
            repository_url="https://github.com/example/bend-tty",
            canonical_url="https://github.com/example/bend-tty",
        )
        project.refresh_from_db()
        original = {f.attname: getattr(project, f.attname) for f in project._meta.fields}

        archive.forwards(apps, self.editor)
        archive.forwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.ARCHIVED)
        for field, value in original.items():
            if field != "status":
                self.assertEqual(getattr(project, field), value)
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 404)
        self.assertNotIn(project, list(ProjectSitemap().items()))
        self.assertIn(sibling, list(ProjectSitemap().items()))
        sibling_page = self.client.get(sibling.get_absolute_url())
        self.assertEqual(sibling_page.status_code, 200)
        self.assertNotContains(sibling_page, archive.SLUG)
        self.assertNotContains(self.client.get(reverse("directory:index")), archive.SLUG)

        archive.backwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.PUBLISHED)
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 200)

    def test_later_curation_is_never_overwritten(self):
        project = self.project(status=Project.Status.DRAFT)
        for operation in (archive.forwards, archive.backwards):
            with self.assertRaisesMessage(RuntimeError, "status changed"):
                operation(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.DRAFT)

    def test_changed_identity_is_not_modified(self):
        project = self.project(repository_url="https://github.com/example/restored")
        with self.assertRaisesMessage(RuntimeError, "identity changed"):
            archive.forwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.Status.PUBLISHED)

    def test_missing_curated_record_is_safe_on_fresh_installs(self):
        archive.forwards(apps, self.editor)
        archive.backwards(apps, self.editor)
        self.assertFalse(Project.objects.exists())
