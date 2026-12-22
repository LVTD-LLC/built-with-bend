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
    guide_slug: str
    guide_text: str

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
            guide_slug="bend-2-http-server",
            guide_text="Run a first Bend 2 HTTP server",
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
            guide_slug="bendoom-random-table",
            guide_text="See how Bendoom's random table works",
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
            guide_slug="bend-2-editor-tools",
            guide_text="Choose a Bend 2 editor setup",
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
            guide_slug="bend-2-package-imports",
            guide_text="Learn how Bend 2 package imports work",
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
            guide_slug="bend-2-formal-verification",
            guide_text="See what real Bend 2 projects prove",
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
