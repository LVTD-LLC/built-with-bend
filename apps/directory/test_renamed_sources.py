from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from .models import Project, SourceLink
from .sitemaps import ProjectSitemap

repair = import_module("apps.directory.migrations.0010_reconcile_renamed_sources")
PUBLISHED_AT = datetime(2026, 10, 2, tzinfo=UTC)
CORRECTED_AT = datetime(2026, 12, 12, tzinfo=UTC)


class RenamedSourceTests(TestCase):
    def setUp(self):
        self.editor = SimpleNamespace(connection=connection)

    def listing(self, slug, **overrides):
        title, repository, links = repair.RENAMES[slug]
        project = Project.objects.create(
            **{
                "slug": slug,
                "title": title[0],
                "description": "A Bend 2 project.",
                "category": "libraries",
                "repository_url": repository[0],
                "canonical_url": repository[0],
                "status": Project.Status.PUBLISHED,
                "published_at": PUBLISHED_AT,
                **overrides,
            }
        )
        for before, _ in links:
            SourceLink.objects.create(project=project, url=before, kind="github")
        return project

    def lattice(self, **overrides):
        return Project.objects.create(
            **{
                "slug": repair.ARCHIVE_SLUG,
                "title": "Lattice",
                "description": "A Python MCP server with Bend 2 laws.",
                "category": "tools",
                "repository_url": repair.ARCHIVE_REPOSITORY,
                "canonical_url": repair.ARCHIVE_REPOSITORY,
                "status": Project.Status.PUBLISHED,
                "published_at": PUBLISHED_AT,
                **overrides,
            }
        )

    def test_forwards_renames_archives_and_is_idempotent_and_reversible(self):
        avalon = self.listing("allegedly")
        stelliferous = self.listing("bend-conv")
        extra = SourceLink.objects.create(
            project=avalon, url="https://x.com/example/status/1", kind="x"
        )
        lattice = self.lattice()

        repair.forwards(apps, self.editor)
        repair.forwards(apps, self.editor)

        lattice.refresh_from_db()
        self.assertEqual(lattice.status, Project.Status.ARCHIVED)
        self.assertEqual(self.client.get(lattice.get_absolute_url()).status_code, 404)
        self.assertNotIn(lattice, list(ProjectSitemap().items()))
        self.assertNotContains(self.client.get(reverse("directory:index")), "/projects/lattice/")

        for project, title in ((avalon, "Avalon"), (stelliferous, "Stelliferous")):
            project.refresh_from_db()
            _, repository, links = repair.RENAMES[project.slug]
            self.assertEqual(project.title, title)
            self.assertEqual(project.repository_url, repository[1])
            self.assertEqual(project.canonical_url, repository[0])
            self.assertEqual(project.status, Project.Status.PUBLISHED)
            response = self.client.get(project.get_absolute_url())
            self.assertContains(response, title)
            for before, after in links:
                self.assertContains(response, f'href="{after}"')
                self.assertNotContains(response, f'href="{before}"')
            self.assertEqual(ProjectSitemap().lastmod(project), CORRECTED_AT)
        extra.refresh_from_db()
        self.assertEqual(extra.url, "https://x.com/example/status/1")
        self.assertIn("/bend/avalon_core.bend", self.client.get(avalon.get_absolute_url()).text)

        repair.backwards(apps, self.editor)
        repair.backwards(apps, self.editor)
        lattice.refresh_from_db()
        self.assertEqual(lattice.status, Project.Status.PUBLISHED)
        for project in (avalon, stelliferous):
            project.refresh_from_db()
            title, repository, links = repair.RENAMES[project.slug]
            self.assertEqual((project.title, project.repository_url), (title[0], repository[0]))
            urls = set(project.sources.values_list("url", flat=True))
            self.assertTrue({before for before, _ in links} <= urls)
            self.assertEqual(ProjectSitemap().lastmod(project), PUBLISHED_AT)

    def test_later_editorial_changes_stop_the_migration(self):
        avalon = self.listing("allegedly", title="Avalon Terminal")
        with self.assertRaisesMessage(RuntimeError, "allegedly title, repository or sources"):
            repair.forwards(apps, self.editor)
        avalon.refresh_from_db()
        self.assertEqual(avalon.repository_url, repair.RENAMES["allegedly"][1][0])

    def test_partially_changed_sources_stop_the_migration(self):
        project = self.listing("bend-conv")
        _, _, links = repair.RENAMES["bend-conv"]
        project.sources.filter(url=links[1][0]).update(url=links[1][1])
        with self.assertRaisesMessage(RuntimeError, "bend-conv title, repository or sources"):
            repair.forwards(apps, self.editor)
        project.refresh_from_db()
        self.assertEqual(project.title, "Bend-Conv")

    def test_lattice_curation_and_identity_are_preserved(self):
        lattice = self.lattice(status=Project.Status.DRAFT)
        with self.assertRaisesMessage(RuntimeError, "Lattice status changed"):
            repair.forwards(apps, self.editor)
        Project.objects.filter(pk=lattice.pk).update(
            status=Project.Status.PUBLISHED, repository_url="https://github.com/example/restored"
        )
        with self.assertRaisesMessage(RuntimeError, "Lattice identity changed"):
            repair.forwards(apps, self.editor)
        lattice.refresh_from_db()
        self.assertEqual(lattice.status, Project.Status.PUBLISHED)

    def test_missing_records_are_safe_on_fresh_installs(self):
        repair.forwards(apps, self.editor)
        repair.backwards(apps, self.editor)
        self.assertFalse(Project.objects.exists())

    def test_lastmod_requires_the_renamed_repository(self):
        project = self.listing("bend-conv")
        self.assertEqual(ProjectSitemap().lastmod(project), PUBLISHED_AT)
