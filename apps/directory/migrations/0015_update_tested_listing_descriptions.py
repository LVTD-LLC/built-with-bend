"""Describe what bend-mem and the bank ledger repository contain now.

Checked on 2026-12-28 while running both projects: bend-mem 1.3.2 has typed buffers, an entity
system and graphics demos besides its allocators, and the ledger repository also holds two
browser games with their own laws.

Text changes only where the old value is still in place. Idempotent and reversible.
"""

from django.db import migrations

DESCRIPTIONS = {
    "bend-mem": (
        "A Bend 2 library for arena and fixed-size pool allocation. Bend code calls native C "
        "functions to allocate memory, save checkpoints and restore an arena to an earlier "
        "state.",
        "A Bend 2 memory library with arena and fixed-size pool allocators, typed buffers and a "
        "small entity component system (ECS) for games. Bend code calls C functions to allocate "
        "memory, save a checkpoint and return an arena to it.\n\n"
        "It also includes OpenGL and Vulkan demos, one of which moves 100,000 particles on the "
        "GPU.",
    ),
    "bend-2-bank-ledger": (
        "Small Bend 2 bank-ledger example with accounts and transfers, plus Bend law and proof "
        "files for transfer and replay conservation.",
        "A small bank ledger in Bend 2 with a proof that transfers never create or destroy "
        "money, whatever the balances and however many transfers you replay.\n\n"
        "The same repository has two browser games with proved rules: Nim against the computer, "
        "and Last Circle, a top-down battle royale with 15 bots.",
    ),
}


def replace(apps, schema_editor, before, after):
    projects = apps.get_model("directory", "Project").objects.using(schema_editor.connection.alias)
    for slug, pair in DESCRIPTIONS.items():
        project = projects.filter(slug=slug).first()
        if project and project.description.replace("\r\n", "\n").strip() == pair[before]:
            projects.filter(pk=project.pk).update(description=pair[after])


def forwards(apps, schema_editor):
    replace(apps, schema_editor, 0, 1)


def backwards(apps, schema_editor):
    replace(apps, schema_editor, 1, 0)


class Migration(migrations.Migration):
    dependencies = [("directory", "0014_refresh_listing_sources")]
    operations = [migrations.RunPython(forwards, backwards)]
