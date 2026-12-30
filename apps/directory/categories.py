"""Public category pages: one clean URL, title and introduction per project type."""

from dataclasses import dataclass
from urllib.parse import urlencode

from django.urls import reverse

from .models import Category


@dataclass(frozen=True)
class CategoryPage:
    value: str
    name: str
    description: str
    intro: str
    # (blog slug, link text), most useful first.
    guides: tuple[tuple[str, str], ...]

    @property
    def heading(self):
        return f"Bend 2 {self.name}"

    def get_absolute_url(self):
        return reverse("directory:category", args=[self.value])


# "Other" mixes courses, puzzle solutions and guides, so it stays a plain filter.
CATEGORY_PAGES = {
    page.value: page
    for page in (
        CategoryPage(
            value=Category.APP,
            name="apps",
            description=(
                "Browse apps and websites written with Bend 2: music players, window managers, "
                "command-line tools, browser workbenches and servers, with links to their sources."
            ),
            intro=(
                "Music players, window managers, browser workbenches, command-line apps and "
                "web backends."
            ),
            guides=(
                ("bend-2-http-server", "Run a first HTTP server"),
                ("bend-2-database", "Store data in SQLite or Postgres"),
                ("bend-2-command-line-tool", "Build a command-line tool"),
            ),
        ),
        CategoryPage(
            value=Category.GAME,
            name="games",
            description=(
                "Browse games made with Bend 2: a Doom level, voxel worlds, Minesweeper, Snake, "
                "chess and Conway's Game of Life, with links to play them or read the code."
            ),
            intro=(
                "A Doom level, voxel worlds, Minesweeper, Snake, chess and several takes on the "
                "Game of Life."
            ),
            guides=(
                ("bend-2-game", "Make a small game"),
                ("bendoom-random-table", "See how a Doom level picks random numbers"),
            ),
        ),
        CategoryPage(
            value=Category.TOOL,
            name="developer tools",
            description=(
                "Browse developer tools for Bend 2: editor extensions, language servers, linters, "
                "formatters, compilers, Nix packages and web frameworks, with links to sources."
            ),
            intro=(
                "Editor extensions, language servers, linters, formatters, compilers and Nix "
                "packages, plus tools written in Bend."
            ),
            guides=(
                ("bend-2-editor-tools", "Choose an editor setup"),
                ("bend-2-command-line-tool", "Build a command-line tool"),
                ("bend-2-package-imports", "Find and import packages"),
            ),
        ),
        CategoryPage(
            value=Category.LIBRARY,
            name="libraries",
            description=(
                "Browse Bend 2 libraries for HTTP, JSON, SQL, files, tensors, graphics, terminal "
                "interfaces and proofs, with links to each project's source."
            ),
            intro=(
                "Packages for HTTP, JSON, SQL, tensors, graphics, terminal interfaces, dates "
                "and proofs."
            ),
            guides=(
                ("bend-2-package-imports", "Learn how package imports work"),
                ("bend-2-json", "Compare five JSON libraries"),
                ("bend-2-database", "Compare database libraries"),
                ("bend-2-http-server", "Compare HTTP servers"),
            ),
        ),
        CategoryPage(
            value=Category.RESEARCH,
            name="research and experiments",
            description=(
                "Browse Bend 2 research and experiments: formal verification, SAT solvers, "
                "benchmarks, compilers and machine-learning prototypes, with links to sources."
            ),
            intro=(
                "Formal verification, SAT solvers, benchmarks, compilers and machine-learning "
                "prototypes."
            ),
            guides=(
                ("bend-2-formal-verification", "See what real projects prove"),
                ("bend-2-vs-tla-plus", "Compare Bend 2 with TLA+"),
                ("bend-2-proof-workflow", "Check your first law"),
            ),
        ),
    )
}


def listing_url(*, category="", page=1, **filters):
    """Link to a catalog view, keeping only meaningful parameters.

    Campaign tags and unknown parameters are dropped so internal links never create
    tracking copies of a listing. A category without other filters uses its own page.
    """
    params = {name: value for name, value in filters.items() if value not in ("", None)}
    if params.get("sort") == "newest":
        del params["sort"]
    if category in CATEGORY_PAGES and not params:
        base = CATEGORY_PAGES[category].get_absolute_url()
    else:
        base = reverse("directory:index")
        if category:
            params = {"category": category, **params}
    if page > 1:
        params["page"] = page
    return f"{base}?{urlencode(params)}" if params else base
