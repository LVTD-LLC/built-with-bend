"""Curated connections between published projects and our guides."""

import json
from datetime import UTC, datetime

# Only these listings are covered by the guide; do not match all editor tools.
EDITOR_GUIDE_PROJECTS = frozenset({"bend2-lsp", "bend-2-for-vs-code-nuxyel"})
EDITOR_GUIDE_ADDED_AT = datetime(2026, 10, 13, tzinfo=UTC)

# Listings mapped in /blog/bend-2-formal-verification (December 7 and 25, 2026 reruns).
VERIFICATION_GUIDE_PROJECTS = frozenset(
    {
        "bean",
        "belajar-fv",
        "bend-orm",
        "bend2lean",
        "bend2legalinspector",
        "bend2rattle",
        "bendverify",
        "flashprove-verifier-in-bend-2",
        "lawful-arrays",
        "lawful-bytes",
        "lawful-fields",
        "lawful-halves",
        "lawful-words",
        "learn-formal-verification-tla-and-bend-2",
        "metaproof",
        "proofguard",
        "proofpack-state",
        "proven-mobile-core",
        "quarter-prime-certificate",
        "stock-reservation-verification-in-bend-2",
        "verified-application-harness",
    }
)
# The note on these listings gained the Bend 2.0.41 results on December 25, 2026.
VERIFICATION_GUIDE_CHECKED_AT = datetime(2026, 12, 25, tzinfo=UTC)

# Listings whose text or source links were corrected by migration 0014.
SOURCES_REFRESHED_PROJECTS = frozenset(
    {
        "bend-2-life",
        "bend-libm",
        "bend-lint",
        "bend-net",
        "bend-partition",
        "bend-qt",
        "bend-svg-studio",
        "bend-tar",
        "bendbis",
        "bendquest",
        "bwf-bend-web-framework",
        "el-cubo-de-edgar",
        "eureka-engine",
        "gladiator-hive-arena",
        "jonlib",
        "the-rules",
    }
)
SOURCES_REFRESHED_AT = datetime(2026, 12, 25, tzinfo=UTC)

# Listings whose text or source links were corrected by migration 0018.
MOVED_SOURCES_PROJECTS = frozenset({"bend-bootstrap", "eukhe", "jonlib"})
MOVED_SOURCES_CORRECTED_AT = datetime(2027, 1, 1, tzinfo=UTC)

# Listings mapped in /blog/bend-2-javascript (December 9, 2026 tests).
JAVASCRIPT_GUIDE_PROJECTS = frozenset(
    {
        "bend-emit",
        "bend-frp",
        "bend-js-loader-tree-shaking-experiment",
        "kami-press",
        "ot-json1-bend",
        "signal-workbench",
    }
)
JAVASCRIPT_GUIDE_ADDED_AT = datetime(2026, 12, 10, tzinfo=UTC)

# Bend 2 listings mapped in /blog/bend-2-advent-of-code (December 24, 2026 tests).
# The guide also names advent-of-code-day-12-in-bend, which is written in Bend 1.
ADVENT_GUIDE_PROJECTS = frozenset(
    {
        "advent-of-bend-2026-larok00",
        "advent-of-code-2026-in-bend-josepedrodias",
        "advent-of-code-in-bend-2",
    }
)
ADVENT_GUIDE_ADDED_AT = datetime(2026, 12, 24, tzinfo=UTC)

# Listings compared in /blog/bend-2-json (December 26, 2026 tests).
JSON_GUIDE_PROJECTS = frozenset({"bend-json", "bend-kit", "bend2-libs", "bend_json", "ezjson"})
JSON_GUIDE_ADDED_AT = datetime(2026, 12, 26, tzinfo=UTC)

# Listings compared in /blog/bend-2-command-line-tool (December 29, 2026 tests).
CLI_GUIDE_PROJECTS = frozenset({"shake"})
CLI_GUIDE_ADDED_AT = datetime(2026, 12, 29, tzinfo=UTC)

# Repositories run in /blog/bend-2-database (December 30, 2026 tests), by listing slug.
DATABASE_GUIDE_REPOSITORIES = {
    "bend-data": "https://github.com/robinmarin/bend-data",
    "bend-kit": "https://github.com/paymog/bend-kit",
    "bend-orm": "https://github.com/tryapparent/bend-orm",
    "bend-pg": "https://github.com/hhefesto/bend-pg",
    "bendkv": "https://github.com/littleBro/BendKV",
    "mylsm": "https://github.com/FabianVegaA/mylsm",
    "typed-sql-for-bend": "https://github.com/Cameron-Lyons/typed-sql",
}
DATABASE_GUIDE_ADDED_AT = datetime(2026, 12, 30, tzinfo=UTC)

# The study rerun in /blog/bend-2-vs-tla-plus (December 27, 2026 tests).
TLA_GUIDE_PROJECT = "learn-formal-verification-tla-and-bend-2"
TLA_GUIDE_REPOSITORY = "https://github.com/derangga/learn-fv"
TLA_GUIDE_ADDED_AT = datetime(2026, 12, 27, tzinfo=UTC)

# Listings with our own dated test results, in templates/directory/tested_notes/<slug>.html.
TESTED_NOTE_REPOSITORIES = {
    "bean": "https://github.com/agent-wrap/bean",
    "bend-2-bank-ledger": "https://github.com/Pranay27sy/bend2-test-project",
    "bend-mem": "https://github.com/midbant/bend-mem",
    "bend-python": "https://github.com/lucaswiman/bend-python",
    "ezhttp": "https://github.com/Emerging-Patterns/ezhttp",
    "quarter-prime-certificate": "https://github.com/Jaredcastorena/quarter-prime-certificate",
    "belajar-fv": "https://github.com/algonacci/belajar-fv",
    "bend-codec": "https://github.com/777genius/bend-codec",
    "bend-net": "https://github.com/naoeosavio/bend-net",
    "bend-parse": "https://github.com/777genius/bend-parse",
    "ezimg": "https://github.com/Emerging-Patterns/ezimg",
    "llamabend": "https://github.com/nuxyel/llama.bend",
    "rustybends": "https://github.com/Josephur/RustyBends",
}
TESTED_NOTES_ADDED_AT = datetime(2026, 12, 28, tzinfo=UTC)
# Notes written after the first batch, by listing slug.
TESTED_NOTE_DATES = dict.fromkeys(
    (
        "belajar-fv",
        "bend-codec",
        "bend-net",
        "bend-parse",
        "ezimg",
        "llamabend",
        "rustybends",
    ),
    datetime(2026, 12, 30, tzinfo=UTC),
)

# Dated source correction; do not change the original publication/sort date.
KNOT_RELEASE_CORRECTED_AT = datetime(2026, 10, 14, tzinfo=UTC)
KNOT_FIRST_USE_REPOSITORY = "https://github.com/MatheusBBarni/knot-node-tooling"
KNOT_FIRST_USE_ADDED_AT = datetime(2026, 11, 4, tzinfo=UTC)

MYLSM_REPOSITORY = "https://github.com/FabianVegaA/mylsm"
MYLSM_API_CORRECTED_AT = datetime(2026, 11, 9, tzinfo=UTC)
MYLSM_SOURCE_PATH_ADDED_AT = datetime(2026, 11, 16, tzinfo=UTC)

HTTP_SERVER_REPOSITORY = "https://github.com/iamsahilsonawane/bend2-http-server"
HTTP_SERVER_CHECKED_AT = datetime(2026, 10, 15, tzinfo=UTC)
HTTP_SERVER_DEMO_ADDED_AT = datetime(2026, 10, 22, tzinfo=UTC)

JENDHUB_REPOSITORY = "https://github.com/LeeeeT/JendHub"
JENDHUB_WEBSITE = "https://jend.leeeet.dev/"
JENDHUB_DESTINATIONS_RESTORED_AT = datetime(2026, 10, 17, tzinfo=UTC)

# The walkthrough uses these two discovery tools, not every package or tool.
PACKAGE_GUIDE_REPOSITORIES = {
    "jendhub": JENDHUB_REPOSITORY,
    "bend-packages": "https://github.com/777genius/bend-packages",
}
PACKAGE_GUIDE_ADDED_AT = datetime(2026, 10, 21, tzinfo=UTC)

BROWSER_EXERCISE_REPOSITORY = "https://github.com/raunak-11/bend-explainer"
BROWSER_EXERCISE_ADDED_AT = datetime(2026, 10, 23, tzinfo=UTC)

NEOVIM_FIRST_USE_REPOSITORY = "https://github.com/nuxyel/bend2-nvim"
NEOVIM_FIRST_USE_ADDED_AT = datetime(2026, 11, 3, tzinfo=UTC)

BENDO_FIRST_USE_REPOSITORY = "https://github.com/opencoredev/bendo"
BENDO_FIRST_USE_ADDED_AT = datetime(2026, 11, 17, tzinfo=UTC)


EZMCP_FIRST_USE_REPOSITORY = "https://github.com/Emerging-Patterns/ezmcp"
EZMCP_FIRST_USE_ADDED_AT = datetime(2026, 11, 5, tzinfo=UTC)


def has_verification_guide(project):
    return project.slug in VERIFICATION_GUIDE_PROJECTS


def has_moved_sources(project):
    return project.slug in MOVED_SOURCES_PROJECTS


def has_refreshed_sources(project):
    return project.slug in SOURCES_REFRESHED_PROJECTS


def has_javascript_guide(project):
    return project.slug in JAVASCRIPT_GUIDE_PROJECTS


def has_advent_guide(project):
    return project.slug in ADVENT_GUIDE_PROJECTS


def has_json_guide(project):
    return project.slug in JSON_GUIDE_PROJECTS


def has_cli_guide(project):
    return project.slug in CLI_GUIDE_PROJECTS


def has_database_guide(project):
    """The guide describes these repositories, so a repurposed listing loses the link."""
    return bool(
        project.repository_url
        and DATABASE_GUIDE_REPOSITORIES.get(project.slug) == project.repository_url
    )


def has_tla_guide(project):
    """Our dated results describe this repository only, not a repurposed listing."""
    return project.slug == TLA_GUIDE_PROJECT and project.repository_url == TLA_GUIDE_REPOSITORY


def has_tested_note(project):
    """Results describe one repository, so a repurposed listing loses them."""
    return bool(
        project.repository_url
        and TESTED_NOTE_REPOSITORIES.get(project.slug) == project.repository_url
    )


def tested_note_checked_at(project):
    return TESTED_NOTE_DATES.get(project.slug, TESTED_NOTES_ADDED_AT)


def tested_note_template(project):
    return f"directory/tested_notes/{project.slug}.html" if has_tested_note(project) else None


def has_ezmcp_first_use(project):
    return project.slug == "ezmcp" and project.repository_url == EZMCP_FIRST_USE_REPOSITORY


def has_bendo_first_use(project):
    return project.slug == "bendo" and project.repository_url == BENDO_FIRST_USE_REPOSITORY


def has_neovim_first_use(project):
    return (
        project.slug == "bend-2-for-neovim"
        and project.repository_url == NEOVIM_FIRST_USE_REPOSITORY
    )


def has_browser_exercise(project):
    return (
        project.slug == "bend-explained" and project.repository_url == BROWSER_EXERCISE_REPOSITORY
    )


def has_package_guide(project):
    return bool(
        project.repository_url
        and PACKAGE_GUIDE_REPOSITORIES.get(project.slug) == project.repository_url
    )


def has_jendhub_destinations(project):
    return (
        project.slug == "jendhub"
        and project.repository_url == JENDHUB_REPOSITORY
        and project.website_url == JENDHUB_WEBSITE
    )


def has_http_server_note(project):
    """Keep the source-specific check off unrelated or repurposed listings."""
    return project.slug == "bend-http-server" and project.repository_url == HTTP_SERVER_REPOSITORY


def has_knot_first_use(project):
    return project.slug == "knot" and project.repository_url == KNOT_FIRST_USE_REPOSITORY


def pocket_workshop_metadata(project, site_url):
    """Describe only the reviewed browser app, never repurposed catalog rows."""
    if (
        project.slug != "bend-2-pocket-workshop"
        or project.repository_url != "https://github.com/np/bend-workshop"
        or project.website_url != "https://np.github.io/bend-workshop/"
    ):
        return None
    description = (
        "Try Bend 2 in a browser editor with examples and proof-hole goals. "
        "See checked first-use results, compiler version and kernel limits."
    )
    page_url = site_url.rstrip("/") + project.get_absolute_url()
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": project.title,
            "url": project.website_url,
            "sameAs": project.repository_url,
            "description": description,
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Web browser",
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Built with Bend", "item": site_url},
                {"@type": "ListItem", "position": 2, "name": project.title, "item": page_url},
            ],
        },
    ]
    # JSON inside a script element must not let a catalog title close the tag.
    schema_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    return {"description": description, "schema_json": schema_json}


# Listings whose GitHub repositories were renamed (checked December 12, 2026).
RENAMED_SOURCE_REPOSITORIES = {
    "allegedly": "https://github.com/emrisca/Avalon",
    "bend-conv": "https://github.com/Kaz9487/Stelliferous",
}
RENAMED_SOURCES_CORRECTED_AT = datetime(2026, 12, 12, tzinfo=UTC)


def has_renamed_source_correction(project):
    return RENAMED_SOURCE_REPOSITORIES.get(project.slug) == project.repository_url


def has_mylsm_correction(project):
    return project.slug == "mylsm" and project.repository_url == MYLSM_REPOSITORY
