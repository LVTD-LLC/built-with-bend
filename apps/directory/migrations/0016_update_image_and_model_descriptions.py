"""Describe what llama.bend, ezimg and Bend SVG Studio contain now.

Checked on 2026-12-30: llama.bend 1.8 also runs Llama 3.2 1B, ezimg 1.6 decodes interlaced and
16-bit PNG, and Bend SVG Studio moved its parsing and image code into separate BendHub packages.

Text changes only where the old value is still in place. Idempotent and reversible.
"""

from django.db import migrations

DESCRIPTIONS = {
    "llamabend": (
        "Bend 2 implementation of Llama-architecture language-model inference for three SmolLM2 "
        "sizes. Typed weight shapes and checked structural laws accompany CPU generation; the "
        "repository compares output against PyTorch.",
        "Runs small language models on the CPU in Bend 2: SmolLM2 in three sizes and Llama 3.2 "
        "1B, for text completion or chat.\n\n"
        "Weight shapes are part of the types, so a weight with the wrong shape does not compile. "
        "Tests compare the generated tokens with PyTorch.",
    ),
    "ezimg": (
        "A Bend 2 image library for raster manipulation and PNG and sequential JPEG encoding and "
        "decoding. It provides pixel access, cropping and blitting; codec coverage is bounded and "
        "full conformance is not claimed.",
        "A Bend 2 library for reading, writing and editing PNG and JPEG images. You can read and "
        "change single pixels, crop, and copy one image onto another.\n\n"
        "It does not read progressive JPEGs, and writes PNGs without compression.",
    ),
}
SVG_STUDIO = (
    "The repository also includes XML, CSS, image decoding, and font-reading components.",
    "Its XML, CSS, image and font code now comes from the author's separate BendHub packages.",
)


def replace(apps, schema_editor, before, after):
    projects = apps.get_model("directory", "Project").objects.using(schema_editor.connection.alias)
    for slug, pair in DESCRIPTIONS.items():
        project = projects.filter(slug=slug).first()
        if project and project.description.replace("\r\n", "\n").strip() == pair[before]:
            projects.filter(pk=project.pk).update(description=pair[after])
    studio = projects.filter(slug="bend-svg-studio").first()
    if studio and SVG_STUDIO[before] in studio.description:
        projects.filter(pk=studio.pk).update(
            description=studio.description.replace(SVG_STUDIO[before], SVG_STUDIO[after])
        )


def forwards(apps, schema_editor):
    replace(apps, schema_editor, 0, 1)


def backwards(apps, schema_editor):
    replace(apps, schema_editor, 1, 0)


class Migration(migrations.Migration):
    dependencies = [("directory", "0015_update_tested_listing_descriptions")]
    operations = [migrations.RunPython(forwards, backwards)]
