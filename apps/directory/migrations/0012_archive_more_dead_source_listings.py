"""Archive three listings whose source repositories have disappeared.

Each repository below returned 404 on the GitHub API and on the web on 2026-12-18 and
again on 2026-12-20, and every source link on its listing returned 404 too. The
lambdasolver2 documentation site at lambdasolver2.github.io/bend-docs also returns 404.
None of the owners has a public replacement repository, so the directory can no longer
show readers the Bend code it describes.

Every change is guarded by the listing's slug, repository and current status, idempotent
and reversible. Records are kept so a listing can be restored if its source returns.
"""


from django.db import migrations

PUBLISHED = "published"
ARCHIVED = "archived"

# slug -> repository URL recorded on the listing
LISTINGS = {
    "cloverleaf": "https://github.com/JackStouffer/bend-cloverleaf",
    "allegedly": "https://github.com/emrisca/Avalon",
    "bend-documentation-lambdasolver2": "https://github.com/lambdasolver2/bend-docs",
}


def normalize(url):
    return (url or "").strip().rstrip("/").lower()


def set_status(apps, schema_editor, expected, replacement):
    projects = apps.get_model("directory", "Project").objects.using(schema_editor.connection.alias)
    pending = []
    for slug, repository in LISTINGS.items():
        project = projects.select_for_update().filter(slug=slug).first()
        # Fresh installations do not contain these curated production records.
        if project is None:
            continue
        if normalize(project.repository_url) != normalize(repository):
            raise RuntimeError(
                f"{slug} identity changed; reconcile the dead-source archive migration."
            )
        if project.status == replacement:
            continue
        if project.status != expected:
            raise RuntimeError(
                f"{slug} status changed; preserve it and reconcile before deployment."
            )
        pending.append(project.pk)
    # Validate every listing before changing any of them.
    projects.filter(pk__in=pending).update(status=replacement)


def forwards(apps, schema_editor):
    set_status(apps, schema_editor, PUBLISHED, ARCHIVED)


def backwards(apps, schema_editor):
    set_status(apps, schema_editor, ARCHIVED, PUBLISHED)


class Migration(migrations.Migration):
    dependencies = [("directory", "0011_archive_dead_source_listings")]
    operations = [migrations.RunPython(forwards, backwards)]
