"""Our own dated results for listed projects on one Bend release (/compatibility/).

Each result describes one repository on the day we ran it. A listing that is
archived or points at another repository drops off the page by itself. When a new
Bend release ships, rerun the projects before changing BEND_VERSION.
"""

from dataclasses import dataclass
from datetime import UTC, datetime

from django.db.models import TextChoices

BEND_VERSION = "2.0.41"
BEND_RELEASED_AT = datetime(2026, 12, 10, tzinfo=UTC)
COMPATIBILITY_UPDATED_AT = datetime(2026, 12, 31, tzinfo=UTC)


class Status(TextChoices):
    WORKS = "works", "Works"
    PARTLY = "partly", "Works in part"
    EDIT = "edit", "Needs an edit"
    FAILS = "fails", "Does not build"


@dataclass(frozen=True)
class Result:
    slug: str
    repository: str
    status: Status
    finding: str
    day: tuple[int, int]
    # Blog slug with the full test, when the listing itself does not show it.
    guide: str = ""

    @property
    def checked_at(self):
        return datetime(2026, *self.day, tzinfo=UTC)

    @property
    def label(self):
        return Status(self.status).label


GITHUB = "https://github.com/"
JSON = "bend-2-json"
DATABASE = "bend-2-database"
PROOFS = "bend-2-formal-verification"
HTTP = "bend-2-http-server"
ADVENT = "bend-2-advent-of-code"
CLI = "bend-2-command-line-tool"

W, P, E, F = Status.WORKS, Status.PARTLY, Status.EDIT, Status.FAILS

RESULTS = tuple(
    Result(slug, GITHUB + repository, status, finding, day, guide)
    for slug, repository, status, finding, day, guide in (
        # Libraries and tools.
        ("typed-sql-for-bend", "Cameron-Lyons/typed-sql", W,
         "The same program saved and read notes in SQLite and in Postgres.", (12, 30), DATABASE),
        ("ezjson", "Emerging-Patterns/ezjson", W,
         "Version 1.5.0.0 read and wrote our JSON files, and its main proof file checks.",
         (12, 26), JSON),
        ("bend_json", "gramrconsulting/bend_json", W,
         "Read and wrote our JSON files, and its main proof file checks.", (12, 26), JSON),
        ("bend-json", "hhefesto/bend-json", W,
         "Version 1.1.0.0 read and wrote our JSON files. It also accepts some invalid JSON.",
         (12, 26), JSON),
        ("bend-pg", "hhefesto/bend-pg", W,
         "Its live test passed on our Postgres server.", (12, 30), DATABASE),
        ("bend-orm", "tryapparent/bend-orm", W,
         "Wrote the SQL we expected, and its proofs check. We did not connect it to "
         "Cloudflare D1.", (12, 30), DATABASE),
        ("bend-data", "robinmarin/bend-data", W,
         "Added up a CSV file correctly, using DuckDB.", (12, 30), DATABASE),
        ("shake", "Emerging-Patterns/shake", W,
         "Version 0.10.0.0 built our small command-line tool.", (12, 29), CLI),
        ("ezhttp", "Emerging-Patterns/ezhttp", W,
         "Version 0.29.0.0 fetched an HTTPS page, and its proofs check.", (12, 28), ""),
        ("bwf-bend-web-framework", "vcombey/bwf", W,
         "The starter site from version 0.1.2.0 built and answered our requests. BWF brings "
         "its own copy of Bend 2.0.41.", (12, 16), HTTP),
        ("bendo", "opencoredev/bendo", W,
         "Its hello server built and answered our requests. The project itself asks for "
         "Bend 2.0.38.", (12, 15), HTTP),
        ("ezimg", "Emerging-Patterns/ezimg", W,
         "Version 1.6.0.0 turned six PNG files into JPEGs, once we built the program first.",
         (12, 30), ""),
        ("bend-parse", "777genius/bend-parse", W,
         "Its README example runs, and its proofs check.", (12, 30), ""),
        ("bend-mem", "midbant/bend-mem", W,
         "The test suite for version 1.3.2 passes. You need a C compiler.", (12, 28), ""),
        ("rustybends", "Josephur/RustyBends", W,
         "The example Rust app builds, and its tests pass.", (12, 30), ""),
        ("bend2rattle", "audreyt/bend2rattle", W,
         "Version 0.1.0 runs. It translated some projects’ laws and refused others.",
         (12, 25), PROOFS),
        ("bend-text", "hhefesto/bend-text", W,
         "Its proofs check, in about two minutes.", (12, 31), ""),
        ("bend-algebra", "hhefesto/bend-algebra", W,
         "All seven modules in its main folder check.", (12, 31), ""),
        ("bend-deck", "hhefesto/bend-deck", W,
         "The GitHub code’s proofs check once bend-frp is cloned next to it. Version 1.0.0.0 "
         "on BendHub does not compile. We did not open a slide deck.",
         (12, 31), ""),
        ("bend-ui", "isabellaherman/Bend-UI", W,
         "All six of its proof files check. We did not open the interface.", (12, 31), ""),
        ("bend-ml", "nuxyel/bend-ml", W,
         "Six of its nine packages pass Bend’s check. The other three, tensor-fork, tensor-gpu "
         "and binary-read, use code that the check does not cover. We did not train a model.",
         (12, 31), ""),
        # Apps, games and puzzles.
        ("bend-2-bank-ledger", "Pranay27sy/bend2-test-project", W,
         "The ledger runs, and all eight of its laws check.", (12, 28), ""),
        ("bend-db", "LouisLotter/bend-db", W,
         "The demo runs, its 16 example tests pass, and its proofs check.", (12, 31), ""),
        ("terrarium", "antomanc/terrarium", W,
         "The renderer builds and drew a picture from numbers we made up. Its proofs check.",
         (12, 31), ""),
        ("bend-2-life", "dicenull/bend2-life", W,
         "Its proofs check. We did not build the desktop or web version.", (12, 31), ""),
        ("advent-of-code-2026-in-bend-josepedrodias", "JosePedroDias/aoc-bend-2026", W,
         "All 12 days ran on their sample inputs, and their proof files check. Day 7 leaves "
         "part 2 of its sample unsolved.",
         (12, 24), ADVENT),
        ("advent-of-bend-2026-larok00", "larok00/advent-of-bend-2026", W,
         "Day 1 ran on a sample input, and its proof file checks.", (12, 24), ADVENT),
        # Proofs and research.
        ("learn-formal-verification-tla-and-bend-2", "derangga/learn-fv", W,
         "Both sets of proofs check.", (12, 27), ""),
        ("quarter-prime-certificate", "Jaredcastorena/quarter-prime-certificate", W,
         "Its own verification script passes.", (12, 28), ""),
        ("proven-mobile-core", "eliesgalvira/proven-mobile-core", W,
         "The proofs for its core rules check.", (12, 25), PROOFS),
        ("verified-application-harness", "zrack/rulepin-harness", W,
         "The two proof files we ran, for loans and cancellations, check.", (12, 25), PROOFS),
        ("stock-reservation-verification-in-bend-2", "Mateus-Gabardo/bend2-verification-impl",
         W, "The proofs for the original function check. The second copy fails on purpose.",
         (12, 25), PROOFS),
        ("bend2lean", "alstrup/bend2lean", W,
         "The proofs for its Taylor-shift example check.", (12, 25), PROOFS),
        ("lawful-halves", "luiscleto/lawful-halves", W, "Its proofs check.", (12, 25), PROOFS),
        ("bend-sat", "sebastian-griego/bend-sat", W,
         "Its example finds a solution, and both proof files check. Its own sat command "
         "expects a separate copy of Bend 2.0.37.", (12, 31), ""),
        # Works in part.
        ("bean", "agent-wrap/bean", P,
         "Builds and runs, but gives many wrong answers on files from newer Lean versions.",
         (12, 28), ""),
        ("bend-kit", "paymog/bend-kit", P,
         "The JSON, SQLite and Postgres packages worked. SQLite numbers must be between 0 and "
         "4,294,967,295. The JSON package’s proofs stop.", (12, 30), DATABASE),
        ("bendlib", "bendlib/bendlib", P,
         "Its bend-mathlib package is made for Bend 2.0.40. Four of the 12 modules check. The "
         "division edit below, made only in nat.bend, brings that to ten.", (12, 31), ""),
        ("bend-codec", "777genius/bend-codec", P,
         "Hexadecimal and UTF-8 work. Base64 needs two functions renamed.", (12, 30), ""),
        ("bend-time", "777genius/bend-time", P,
         "Dates, durations and ISO 8601 work. The two time-zone examples do not compile "
         "until you change their imports.",
         (12, 31), ""),
        ("bend2-libs", "qasimkamran/Bend2-libs", P,
         "The JSON parser works. The proofs for its encryption code fail.", (12, 26), JSON),
        ("bend-python", "lucaswiman/bend-python", P,
         "The PyPI release needs Bend 2.0.28. The newer code on GitHub works if your function "
         "has its own file.", (12, 28), ""),
        # Needs an edit.
        ("llamabend", "nuxyel/llama.bend", E,
         "Made for Bend 2.0.40. One command fixes the build.", (12, 30), ""),
        ("belajar-fv", "algonacci/belajar-fv", E,
         "The discount lesson’s proof fails. One command fixes it.", (12, 30), ""),
        ("flashprove-verifier-in-bend-2", "AbdelStark/flashprove-bend-verifier", E,
         "Made for Bend 2.0.40. Two changed lines fix its proofs.", (12, 25), PROOFS),
        ("lawful-words", "luiscleto/lawful-words", E,
         "Four changed lines fix its proofs.", (12, 25), PROOFS),
        ("lawful-arrays", "luiscleto/lawful-arrays", E,
         "Checks once lawful-words is fixed.", (12, 25), PROOFS),
        ("lawful-bytes", "luiscleto/lawful-bytes", E,
         "Checks once lawful-words is fixed.", (12, 25), PROOFS),
        ("lawful-fields", "luiscleto/lawful-fields", E,
         "Checks once lawful-words is fixed and one more line is changed.", (12, 25), PROOFS),
        # Does not build.
        ("bend-net", "naoeosavio/bend-net", F,
         "Does not compile on Bend 2.0.40 or 2.0.41.", (12, 30), ""),
        ("mylsm", "FabianVegaA/mylsm", F,
         "Version 0.6.0.2 does not build. It works on Bend 2.0.40.", (12, 30), DATABASE),
        ("bendkv", "littleBro/BendKV", F,
         "Made for its own changed copy of Bend 2.0.35, and it worked that way. One of its "
         "names is now taken by Bend.", (12, 31), DATABASE),
        ("proofpack-state", "bkase/proofpack-state", F,
         "Asks for Bend 2.0.32. One of its names is now taken by Bend.", (12, 25), PROOFS),
        ("bendoom", "eliesgalvira/bendoom", F,
         "The source does not compile. The project builds with its own copy of Bend 2.0.26, "
         "which we did not run.", (12, 31), ""),
        ("portal-bend", "danielhe4rt/portal-bend", F,
         "Asks for Bend 2.0.10. Mouse input has changed since then.", (12, 31), ""),
    )
)  # fmt: skip
RESULTS_BY_SLUG = {result.slug: result for result in RESULTS}


def compatibility_result(project):
    """Return our result for this listing, unless it now points at another repository."""
    result = RESULTS_BY_SLUG.get(project.slug)
    return result if result and result.repository == project.repository_url else None


def compatibility_groups(projects):
    """Group published projects by status, then by title so a name is easy to find."""
    rows = [(project, compatibility_result(project)) for project in projects]
    rows = sorted((row for row in rows if row[1]), key=lambda row: row[0].title.casefold())
    return [(status, [row for row in rows if row[1].status == status]) for status in Status]
