"""Bring one Advent of Code listing up to date with its repository.

JosePedroDias/aoc-bend-2026 held a Day 1 runner when it was listed. At commit 0179e75
(checked 2026-12-24) it has a solution, laws and a proof file for all twelve days.

The change is guarded by the listing's repository and exact description, idempotent and
reversible. A description edited since then is left alone.
"""

from django.db import migrations

SLUG = "advent-of-code-2026-in-bend-josepedrodias"
REPOSITORY = "https://github.com/JosePedroDias/aoc-bend-2026"
BEFORE = (
    "An independently authored Advent of Code solutions repository in Bend 2, with a Day 1 "
    "runner and a companion drawing library."
)
AFTER = (
    "Advent of Code 2026 solutions in Bend 2 for all twelve days, each with laws and a proof "
    "file, plus shared parsing helpers and a drawing library."
)


def replace(apps, schema_editor, before, after):
    projects = apps.get_model("directory", "Project").objects.using(schema_editor.connection.alias)
    projects.filter(slug=SLUG, repository_url=REPOSITORY, description=before).update(
        description=after
    )


def forwards(apps, schema_editor):
    replace(apps, schema_editor, BEFORE, AFTER)


def backwards(apps, schema_editor):
    replace(apps, schema_editor, AFTER, BEFORE)


class Migration(migrations.Migration):
    dependencies = [("directory", "0012_archive_more_dead_source_listings")]
    operations = [migrations.RunPython(forwards, backwards)]
