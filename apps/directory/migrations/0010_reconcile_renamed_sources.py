"""Reconcile three listings whose GitHub repositories were renamed.

Checked on 2026-12-12:
- celtiberi/lattice now redirects to celtiberi/bowthruster, a Python tool whose Bend laws
  were removed on 2026-11-10. No Bend source remains, so the listing is archived.
- emrisca/allegedly is now emrisca/Avalon. Its Bend model moved to bend/avalon_core.bend
  (the old path returns 404); the title and sources follow the new name.
- Kaz9487/Bend-Conv is now Kaz9487/Stelliferous, still a Bend 2 tensor library; the title
  and sources follow the new name instead of relying on GitHub redirects.

Every change is guarded by the listing's slug and source identity, idempotent and
reversible. Records are kept.
"""

from django.db import migrations

ARCHIVE_SLUG = "lattice"
ARCHIVE_REPOSITORY = "https://github.com/celtiberi/lattice"
PUBLISHED = "published"
ARCHIVED = "archived"

AVALON = "https://github.com/emrisca/Avalon"
AVALON_COMMIT = "787f930f9ff19ebc213ecb21e0261c60e864f514"
STELLIFEROUS = "https://github.com/Kaz9487/Stelliferous"

# slug -> (title before, title after), (repository before, after), ((source before, after), ...)
RENAMES = {
    "allegedly": (
        ("Allegedly", "Avalon"),
        ("https://github.com/emrisca/allegedly", AVALON),
        (
            ("https://github.com/emrisca/allegedly", AVALON),
            (
                "https://github.com/emrisca/allegedly/blob/main/README.md",
                AVALON + "/blob/main/README.md",
            ),
            (
                "https://github.com/emrisca/allegedly/blob/main/bend/allegedly_core.bend",
                f"{AVALON}/blob/{AVALON_COMMIT}/bend/avalon_core.bend",
            ),
        ),
    ),
    "bend-conv": (
        ("Bend-Conv", "Stelliferous"),
        ("https://github.com/Kaz9487/Bend-Conv", STELLIFEROUS),
        (
            ("https://github.com/Kaz9487/Bend-Conv", STELLIFEROUS),
            (
                "https://github.com/Kaz9487/Bend-Conv/blob/main/README.md",
                STELLIFEROUS + "/blob/main/README.md",
            ),
            (
                "https://github.com/Kaz9487/Bend-Conv/blob/main/examples/array_basics.bend",
                STELLIFEROUS + "/blob/main/examples/array_basics.bend",
            ),
        ),
    ),
}


def set_archive_status(projects, expected, replacement):
    project = projects.select_for_update().filter(slug=ARCHIVE_SLUG).first()
    # Fresh installations do not contain these curated production records.
    if project is None:
        return
    if project.repository_url != ARCHIVE_REPOSITORY:
        raise RuntimeError("Lattice identity changed; reconcile the archive migration.")
    if project.status == replacement:
        return
    if project.status != expected:
        raise RuntimeError("Lattice status changed; preserve it and reconcile before deployment.")
    projects.filter(pk=project.pk).update(status=replacement)


def state(project, sources, side):
    title, repository, links = RENAMES[project.slug]
    urls = set(sources.filter(project=project).values_list("url", flat=True))
    wanted = {pair[side] for pair in links}
    unwanted = {pair[1 - side] for pair in links}
    return (
        project.title == title[side]
        and project.repository_url == repository[side]
        and wanted <= urls
        and not unwanted & urls
    )


def rename(projects, sources, slug, side):
    """Move one listing to side 1 (new names) or side 0 (original names)."""
    project = projects.select_for_update().filter(slug=slug).first()
    if project is None:
        return
    if state(project, sources, side):
        return
    if not state(project, sources, 1 - side):
        raise RuntimeError(
            f"{slug} title, repository or sources changed; preserve them and reconcile."
        )
    title, repository, links = RENAMES[slug]
    for pair in links:
        sources.filter(project=project, url=pair[1 - side]).update(url=pair[side])
    projects.filter(pk=project.pk).update(title=title[side], repository_url=repository[side])


def apply(apps, schema_editor, side):
    alias = schema_editor.connection.alias
    projects = apps.get_model("directory", "Project").objects.using(alias)
    sources = apps.get_model("directory", "SourceLink").objects.using(alias)
    if side:
        set_archive_status(projects, PUBLISHED, ARCHIVED)
    else:
        set_archive_status(projects, ARCHIVED, PUBLISHED)
    for slug in RENAMES:
        rename(projects, sources, slug, side)


def forwards(apps, schema_editor):
    apply(apps, schema_editor, 1)


def backwards(apps, schema_editor):
    apply(apps, schema_editor, 0)


class Migration(migrations.Migration):
    dependencies = [("directory", "0009_archive_bend_trace_context")]
    operations = [migrations.RunPython(forwards, backwards)]
