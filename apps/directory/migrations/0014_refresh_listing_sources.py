"""Bring 21 listings back in line with their repositories.

Checked on 2026-12-25 by opening every source link on every published listing:
- Hedronite/rust-tops removed Bend on 2026-12-04 and monotykamary/reflex replaced its Bend
  daemon with TypeScript on 2026-11-24. Neither has a Bend file left, so both are archived.
- jonathanperis/jonlib restarted in Blood on 2026-12-24 and was renamed Fletch on 2026-12-25. Its Bend 2 version is
  kept at the archive/bend2 tag, so the listing describes and links to that tag.
- bend2rattle 0.1.0 translates far more of Bend than the listing said (reported by its author).
- Five repositories were renamed. Links follow the new names, and so do three titles.
- Sixteen links to files that were moved or removed now open a current file.

Archiving is guarded by slug, repository and status. Text and links change only where the old
value is still in place, so later edits are left alone. Idempotent and reversible.
"""

from django.db import migrations

PUBLISHED = "published"
ARCHIVED = "archived"

ARCHIVE = {
    "rust-testing-and-optimization-protocol-suite": "https://github.com/Hedronite/rust-tops",
    "reflex": "https://github.com/monotykamary/reflex",
}

GITHUB = "https://github.com/"
B2R = GITHUB + "audreyt/bend2rattle"
JONLIB = GITHUB + "jonathanperis/jonlib"
FLETCH = GITHUB + "jonathanperis/fletch"
TAR, TAR_NEW = GITHUB + "nicolas-abril/bend2-tar-demo", GITHUB + "nicolas-abril/gralha-tar"
RULES, RULES_NEW = (
    GITHUB + "James-AdaptIntel/uk-proved-rules",
    GITHUB + "James-AdaptIntel/proved-rules",
)
HARNESS, HARNESS_NEW = (
    GITHUB + "zrack/verified-application-harness-public",
    GITHUB + "zrack/rulepin-harness",
)
FLASH, FLASH_NEW = (
    GITHUB + "AbdelStark/fv-flashprove-bend-verifier",
    GITHUB + "AbdelStark/flashprove-bend-verifier",
)
CUBO, CUBO_NEW = GITHUB + "hhefesto/elcubodeedgar", GITHUB + "hhefesto/elcubodeleo"
LIBM = GITHUB + "hhefesto/bend-libm/blob/"
QT = GITHUB + "Bobini1/bend-qt/blob/"
NET = GITHUB + "naoeosavio/bend-net/blob/"
BWF = GITHUB + "vcombey/bwf/blob/main/examples/canonical/"
LINT = GITHUB + "MattCozendey/bend-lint/blob/main/src/"

# slug -> ((URL before, URL after), ...), applied to source, repository and website links
LINKS = {
    "bend2rattle": (
        (B2R + "/blob/main/boot/backend.bend", B2R + "/blob/main/examples/transfer/LAWS.bend"),
    ),
    "jonlib": (
        (JONLIB, FLETCH + "/tree/archive/bend2"),
        (JONLIB + "/blob/main/README.md", FLETCH + "/blob/archive/bend2/README.md"),
    ),
    "bend-tar": (
        (TAR, TAR_NEW),
        (TAR + "/blob/main/README.md", TAR_NEW + "/blob/main/README.md"),
        (TAR + "/blob/main/tar.bend", TAR_NEW + "/blob/main/tar.bend"),
    ),
    "the-rules": (
        (RULES, RULES_NEW),
        (RULES + "/blob/main/README.md", RULES_NEW + "/blob/main/README.md"),
        (
            RULES + "/blob/main/rules/cdpa_duration/MODEL.bend",
            RULES_NEW + "/blob/main/rules/cdpa_duration/MODEL.bend",
        ),
    ),
    "verified-application-harness": (
        (HARNESS, HARNESS_NEW),
        (HARNESS + "/blob/main/README.md", HARNESS_NEW + "/blob/main/README.md"),
        (
            HARNESS + "/blob/main/contracts/library-loan/bend/model.bend",
            HARNESS_NEW + "/blob/main/contracts/library-loan/bend/model.bend",
        ),
    ),
    "flashprove-verifier-in-bend-2": (
        (FLASH, FLASH_NEW),
        (FLASH + "/blob/main/README.md", FLASH_NEW + "/blob/main/README.md"),
        (
            FLASH + "/blob/main/src/commitment_cli.bend",
            FLASH_NEW + "/blob/main/src/commitment.bend",
        ),
    ),
    "el-cubo-de-edgar": (
        ("https://elcubodeedgar.hhefesto.dev", "https://elcubodeleo.hhefesto.dev"),
        (CUBO, CUBO_NEW),
        (CUBO + "/blob/master/README.md", CUBO_NEW + "/blob/master/README.md"),
        (CUBO + "/blob/master/Search.bend", CUBO_NEW + "/blob/master/Search.bend"),
    ),
    "bend-libm": (
        (LIBM + "main/README.md", LIBM + "master/README.md"),
        (LIBM + "main/Exp.bend", LIBM + "master/Exp.bend"),
    ),
    "bwf-bend-web-framework": (
        (BWF + "Controller/Articles/Index.bend", BWF + "routes/articles/query.bend"),
    ),
    "gladiator-hive-arena": (
        (
            GITHUB + "jotuel/gladiator/blob/main/README.md",
            GITHUB + "jotuel/gladiator/blob/main/readme.md",
        ),
    ),
    "bend-2-life": (
        (
            GITHUB + "dicenull/bend2-life/blob/main/main.bend",
            GITHUB + "dicenull/bend2-life/blob/main/core/main.bend",
        ),
    ),
    "eureka-engine": (
        (
            GITHUB + "phenomenon0/eureka-engine/blob/main/engine.bend",
            GITHUB + "phenomenon0/eureka-engine/blob/main/engine_gpu.bend",
        ),
    ),
    "bendbis": (
        (
            GITHUB + "hhefesto/bendbis/blob/main/src/Check.bend",
            GITHUB + "hhefesto/bendbis/blob/master/impl/Check.bend",
        ),
    ),
    "bend-partition": (
        (
            GITHUB + "Lulzx/bend-partition/blob/main/README.md",
            GITHUB + "Lulzx/bend-partition/blob/main/readme.md",
        ),
    ),
    "bend-qt": (
        (QT + "main/README.md", QT + "master/README.md"),
        (QT + "main/examples/qt612/actions.bend", QT + "master/examples/qt612/button.bend"),
    ),
    "bend-lint": (
        (LINT + "lint.ts", LINT + "bend-lint-rules/language/decreasing_call.bend"),
    ),
    "bend-net": (
        (NET + "main/README.md", NET + "bend-net/README.md"),
        (NET + "main/lib/http.bend", NET + "bend-net/lib/http.bend"),
    ),
    "bendquest": (
        (
            GITHUB + "nicolas-abril/bend2-bendquest-demo/blob/main/game.bend",
            GITHUB + "nicolas-abril/bend2-bendquest-demo/blob/main/battle.bend",
        ),
    ),
    "bend-svg-studio": (
        (
            GITHUB + "nicolas-abril/bend2-svg-demo/blob/main/svg.bend",
            GITHUB + "nicolas-abril/bend2-svg-demo/blob/main/render.bend",
        ),
    ),
}

TITLES = {
    "bend-tar": ("Bend Tar", "Gralha Tar"),
    "verified-application-harness": ("Verified Application Harness", "RulePin Harness"),
    "el-cubo-de-edgar": ("El cubo de Edgar", "El cubo de Leo"),
}

DESCRIPTIONS = {
    "bend2rattle": (
        "Translates a subset of Bend 2 into Rattle source and AnTT specifications. Its Bend "
        "emission core generates code, and a manifest maps supplied laws to their targets.",
        "Translates Bend 2 programs and their laws into Rattle, a Rust-like language that can "
        "prove properties of the compiled x86-64 program itself. With --read-back, Bend has to prove that "
        "the translation says the same as your program, or nothing is written.\n\n"
        "Version 0.1.0 is made for Bend 2.0.41. Its README reports that 1,372 of the 1,388 "
        "runnable programs in Bend's own repository translate, and that --read-back confirms "
        "1,032 of them. Translating needs Bun on macOS or Linux. Running Rattle's proofs needs "
        "x86-64 Linux and a Rattle compiler built from source.",
    ),
    "jonlib": (
        "Early graphics and game-programming library written in Bend 2, currently focused on "
        "headless image drawing and math.",
        "A graphics and game-programming library for Bend 2, inspired by raylib. It covers "
        "shapes, images, text, audio, 3D models, cameras and input, and its README reports Bend "
        "versions of all 223 raylib examples.\n\n"
        "The Bend 2 version is no longer developed. On December 24, 2026 the author restarted "
        "the project in another language, Blood, and renamed it Fletch a day later. The Bend code "
        "is kept at the archive/bend2 tag, which the links here open.",
    ),
    "bend-tar": (
        "A command-line archiver written in Bend that creates, lists, and extracts ustar "
        "archives, with optional gzip compression. Its Bend implementation includes a DEFLATE "
        "encoder and decoder using LZ77 and Huffman coding.\n\n"
        "A matching C implementation provides a comparison target, and smoke checks compare "
        "archives and extracted files. The project demonstrates streaming archive work and "
        "bounded compression batches in Bend. It currently handles explicitly named files and "
        "skips directory entries rather than providing a complete replacement for system tar.",
        "A command-line archiver written in Bend that creates, lists and extracts .tar and "
        ".tar.gz files. It implements gzip, DEFLATE and CRC-32 itself, reads ustar, pax and GNU "
        "long names, and handles directories, regular files, symbolic links, hard links and "
        "FIFOs.\n\n"
        "A C twin uses the same commands. The README says the Bend version has a formally "
        "checked core and was tested on macOS with Bend 2.0.40. It was listed here before as "
        "Bend Tar.",
    ),
    "the-rules": (
        "Models UK copyright duration and Carer’s Allowance earnings rules in Bend 2, with "
        "machine-checked claims and JavaScript builds.",
        "Ten UK, EU and financial regulatory rules written as small Bend 2 programs, including "
        "copyright duration, Carer’s Allowance earnings and Section 75 credit claims. Claims "
        "about each rule are proved in Bend 2, and the rules are built into JavaScript modules "
        "for Node, browsers and an MCP server. The proofs cover the author’s stated readings of "
        "the law, and the project is not legal advice.",
    ),
}


def same_text(left, right):
    return left.replace("\r\n", "\n").strip() == right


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
            for field in ("repository_url", "website_url"):
                projects.filter(slug=slug, **{field: old}).update(**{field: new})


def replace_text(projects, before, after):
    for slug, pair in TITLES.items():
        projects.filter(slug=slug, title=pair[before]).update(title=pair[after])
    for slug, pair in DESCRIPTIONS.items():
        project = projects.filter(slug=slug).first()
        if project and same_text(project.description, pair[before]):
            projects.filter(pk=project.pk).update(description=pair[after])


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
    dependencies = [("directory", "0013_update_aoc_description")]
    operations = [migrations.RunPython(forwards, backwards)]
