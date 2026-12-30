from datetime import UTC, datetime
from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from .editorial import (
    TESTED_NOTE_DATES,
    TESTED_NOTE_REPOSITORIES,
    TESTED_NOTES_ADDED_AT,
)
from .models import Category, Project
from .sitemaps import ProjectSitemap

migration = import_module("apps.directory.migrations.0015_update_tested_listing_descriptions")
later = import_module("apps.directory.migrations.0016_update_image_and_model_descriptions")
EDITOR = SimpleNamespace(connection=connection)
HEADING = b'id="tested-note-heading"'


class TestedNoteTests(TestCase):
    def project(self, slug, repository_url, description="A Bend 2 project."):
        return Project.objects.create(
            slug=slug,
            title=slug,
            canonical_url=f"https://example.com/{slug}",
            repository_url=repository_url,
            description=description,
            category=Category.TOOL,
            status=Project.Status.PUBLISHED,
            published_at=datetime(2026, 11, 1, tzinfo=UTC),
        )

    def test_each_listing_shows_its_results_once_before_the_sources(self):
        for slug, repository in TESTED_NOTE_REPOSITORIES.items():
            with self.subTest(slug=slug):
                project = self.project(slug, repository)
                content = self.client.get(project.get_absolute_url()).content
                self.assertEqual(content.count(HEADING), 1)
                self.assertLess(content.index(HEADING), content.index(b'class="sources"'))
                date = TESTED_NOTE_DATES.get(slug, TESTED_NOTES_ADDED_AT)
                self.assertIn(f'<time datetime="{date:%Y-%m-%d}">'.encode(), content)
                self.assertEqual(ProjectSitemap().lastmod(project), date)

    def test_results_stay_off_repurposed_and_other_listings(self):
        for slug, repository in (
            ("bean", "https://github.com/example/other"),
            ("ezjson", "https://github.com/Emerging-Patterns/ezjson"),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(self.project(slug, repository).get_absolute_url())
                self.assertNotContains(response, "tested-note-heading")

    def test_description_update_is_reversible_and_keeps_later_edits(self):
        slug, (before, after) = next(iter(migration.DESCRIPTIONS.items()))
        project = self.project(slug, TESTED_NOTE_REPOSITORIES[slug], before)
        for step, expected in (
            (migration.forwards, after),
            (migration.forwards, after),
            (migration.backwards, before),
        ):
            step(apps, EDITOR)
            project.refresh_from_db()
            self.assertEqual(project.description, expected)
        Project.objects.filter(pk=project.pk).update(description="Edited since.")
        migration.forwards(apps, EDITOR)
        project.refresh_from_db()
        self.assertEqual(project.description, "Edited since.")

    def test_later_description_updates_are_reversible(self):
        texts = dict(later.DESCRIPTIONS)
        intro = "An SVG viewer and editor. "
        texts["bend-svg-studio"] = tuple(intro + text for text in later.SVG_STUDIO)
        for slug, (before, after) in texts.items():
            with self.subTest(slug=slug):
                project = self.project(slug, f"https://github.com/example/{slug}", before)
                for step, expected in (
                    (later.forwards, after),
                    (later.forwards, after),
                    (later.backwards, before),
                ):
                    step(apps, EDITOR)
                    project.refresh_from_db()
                    self.assertEqual(project.description, expected)
