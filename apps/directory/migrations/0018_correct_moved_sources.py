"""Correct five listings whose source files moved or whose Bend code is gone.

Checked on 2027-01-01 by opening every source link on every published listing:
- Josephur/Gaudium removed its Bend proofs on 2026-12-30 and AfkaraLP/ibeatkids rewrote its
  server in Blood on 2026-12-27. Neither keeps Bend code that runs, so both are archived.
- jonathanperis/fletch no longer has the archive/bend2 tag. The last Bend commit of Jonlib
  still opens by its hash, so the listing links to that.
- Files in gildrb/eukhe and MattCozendey/bend-bootstrap moved to new folders.

Archiving is guarded by slug, repository and status. Text and links change only where the old
value is still in place, so later edits are left alone. Idempotent and reversible.
"""

from django.db import migrations

PUBLISHED = "published"
ARCHIVED = "archived"

GITHUB = "https://github.com/"
ARCHIVE = {
    "gaudium": GITHUB + "Josephur/Gaudium",
    "ibeatkids-reconstruction-backend": GITHUB + "AfkaraLP/ibeatkids",
}

EUKHE = GITHUB + "gildrb/eukhe/blob/main/"
BOOTSTRAP = GITHUB + "MattCozendey/bend-bootstrap/blob/main/src/Compiler/"
FLETCH = GITHUB + "jonathanperis/fletch/"
JONLIB_COMMIT = "b2fe640efe82a58cd4e5ac1eda448a9aa6a21b9c"

# slug -> ((URL before, URL after), ...), applied to source and repository links
LINKS = {
    "jonlib": (
        (FLETCH + "tree/archive/bend2", FLETCH + "tree/" + JONLIB_COMMIT),
        (
            FLETCH + "blob/archive/bend2/README.md",
            FLETCH + "blob/" + JONLIB_COMMIT + "/README.md",
        ),
    ),
    "eukhe": (
        (EUKHE + "bend/admission.bend", EUKHE + "verification/bend/admission.bend"),
        (EUKHE + ".github/scripts/bend_core.py", EUKHE + "tools/ci/bend_core.py"),
    ),
    "bend-bootstrap": ((BOOTSTRAP + "impl.bend", BOOTSTRAP + "Drive/impl.bend"),),
}

JONLIB_TEXT = (
    "The Bend code is kept at the archive/bend2 tag, which the links here open.",
    "The links here open the last Bend version, from December 21, 2026.",
)


def set_status(projects, expected, replacement):
    pending = []
    for slug, repository in ARCHIVE.items():
        project = projects.select_for_update().filter(slug=slug).first()
        # Fresh installations do not contain these curated production records.
        if project is None:
            continue
        if project.repository_url != repository:
            raise RuntimeError(f"{slug} identity changed; reconcile the archive migration.")
        if project.status == replacement:
            continue
        if project.status != expected:
            raise RuntimeError(f"{slug} status changed; preserve it and reconcile.")
        pending.append(project.pk)
    projects.filter(pk__in=pending).update(status=replacement)


def replace_links(projects, sources, before, after):
    for slug, pairs in LINKS.items():
        for pair in pairs:
            old, new = pair[before], pair[after]
            links = sources.filter(project__slug=slug)
            if not links.filter(url=new).exists():
                links.filter(url=old).update(url=new)
            projects.filter(slug=slug, repository_url=old).update(repository_url=new)


def replace_text(projects, before, after):
    project = projects.filter(slug="jonlib").first()
    if project and JONLIB_TEXT[before] in project.description:
        projects.filter(pk=project.pk).update(
            description=project.description.replace(JONLIB_TEXT[before], JONLIB_TEXT[after])
        )


def models(apps, schema_editor):
    alias = schema_editor.connection.alias
    return (
        apps.get_model("directory", "Project").objects.using(alias),
        apps.get_model("directory", "SourceLink").objects.using(alias),
    )


def forwards(apps, schema_editor):
    projects, sources = models(apps, schema_editor)
    set_status(projects, PUBLISHED, ARCHIVED)
    replace_links(projects, sources, 0, 1)
    replace_text(projects, 0, 1)


def backwards(apps, schema_editor):
    projects, sources = models(apps, schema_editor)
    set_status(projects, ARCHIVED, PUBLISHED)
    replace_links(projects, sources, 1, 0)
    replace_text(projects, 1, 0)


class Migration(migrations.Migration):
    dependencies = [("directory", "0017_project_repository_facts")]
    operations = [migrations.RunPython(forwards, backwards)]
