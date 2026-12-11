"""Archive the Bend Trace Context listing after its only source repository disappeared.

The repository and every source link on the listing returned 404 on 2026-12-09 and
2026-12-11, and the repository no longer appears among the author's public repositories.
Archiving keeps the curated record so it can be restored if the source returns.
"""

from django.db import migrations

SLUG = "bend-trace-context"
REPOSITORY = "https://github.com/LucasGois1/bend-trace-context"
PUBLISHED = "published"
ARCHIVED = "archived"


def set_status(apps, schema_editor, expected, replacement):
    projects = apps.get_model("directory", "Project").objects.using(schema_editor.connection.alias)
    project = projects.select_for_update().filter(slug=SLUG).first()
    # Fresh installations do not contain this curated production record.
    if project is None:
        return
    if project.repository_url != REPOSITORY:
        raise RuntimeError("Bend Trace Context identity changed; reconcile the archive migration.")
    if project.status == replacement:
        return
    if project.status != expected:
        raise RuntimeError(
            "Bend Trace Context status changed; preserve it and reconcile before deployment."
        )
    projects.filter(pk=project.pk).update(status=replacement)


def forwards(apps, schema_editor):
    set_status(apps, schema_editor, PUBLISHED, ARCHIVED)


def backwards(apps, schema_editor):
    set_status(apps, schema_editor, ARCHIVED, PUBLISHED)


class Migration(migrations.Migration):
    dependencies = [("directory", "0008_correct_mylsm_durable_api")]
    operations = [migrations.RunPython(forwards, backwards)]
