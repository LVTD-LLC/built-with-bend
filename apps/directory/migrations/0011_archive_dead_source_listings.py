"""Archive eight listings whose source repositories have disappeared.

Each repository below returned 404 on the GitHub API and on the web on 2026-12-11 and
again on 2026-12-13, and every source link on its listing returned 404 too. None of the
owners has a public replacement repository, so the directory can no longer show readers
the Bend code it describes.

Plow is included for the same reason. Its project site now redirects to tryplow.com, which
does not mention Bend and links only to an archive repository that is not public, so the
live site cannot replace the missing source.

Every change is guarded by the listing's slug, repository and current status, idempotent
and reversible. Records are kept so a listing can be restored if its source returns.
"""

from django.db import migrations

PUBLISHED = "published"
ARCHIVED = "archived"

# slug -> repository URL recorded on the listing
LISTINGS = {
    "plow": "https://github.com/tryapparent/plow",
    "pubend": "https://github.com/drawmeanelephant/pubend",
    "bendown": "https://github.com/drawmeanelephant/bendown",
    "heph-v3": "https://github.com/wimpheling/heph-v3",
    "f-platform": "https://github.com/PedroAVJ/f-platform",
    "fs-near-function": "https://github.com/PedroAVJ/near-bend",
    "bend-quantum-simulator": "https://github.com/splch/bend2-quantum-simulator",
    "bend2-footsies": "https://github.com/qasimkamran/Bend2-Footsies",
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
    dependencies = [("directory", "0010_reconcile_renamed_sources")]
    operations = [migrations.RunPython(forwards, backwards)]
