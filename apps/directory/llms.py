"""/llms.txt: instructions for an AI agent using the directory (llmstxt.org layout).

It explains how to search, read and cite the catalog rather than listing it. The
accepted filter values come from the same choices the directory uses, so they
cannot drift.
"""

from django.urls import reverse

from built_with_bend.sitemaps import public_site_url

from .compatibility import BEND_VERSION
from .models import Category, Project, SourceKind

SOURCE_URL = "https://github.com/LVTD-LLC/built-with-bend"
PAGE_SIZE = 24
SORTS = ("newest", "stars", "likes")


def codes(values):
    return ", ".join(f"`{value}`" for value in values)


def render_llms_txt():
    base = public_site_url()

    def link(title, path, description=""):
        suffix = f": {description}" if description else ""
        return f"- [{title}]({base}{path}){suffix}"

    total = Project.objects.filter(status=Project.Status.PUBLISHED).count()
    noun = "project" if total == 1 else "projects"
    home = f"{base}{reverse('directory:index')}"
    lines = [
        "# Built with Bend",
        "",
        "> A hand-picked directory of apps, games, developer tools, libraries and research "
        "written in Bend 2. Use it to find Bend 2 projects for a job, to see what a named "
        "project is, and to reach its source or original post.",
        "",
        f"The directory lists {total} {noun}. A person reviews each one before it is published. "
        "This is an independent site, not affiliated with the Bend team.",
        "",
        "How to use it as an agent:",
        "",
        f"- **Search projects.** Request `{home}?q=...` and read the HTML; there is no public "
        "JSON API. All parameters are optional and combine: `q` (text in the title, description "
        f"or author), `category` ({codes(Category.values)}), `source` (where the project was "
        f"found: {codes(SourceKind.values)}), `min_stars` and `min_likes` (whole numbers: GitHub "
        f"stars and likes on X), `sort` ({codes(SORTS)}; the first is the default) and `page`. "
        f"Results come {PAGE_SIZE} to a page. Unknown values are ignored.",
        f"- **Read one project.** `{base}/projects/{{slug}}/` says what the project does and who "
        "made it, and links its website, its repository and the original posts it was found "
        "through. Slugs are in the search results and the sitemap.",
        f"- **Check that a project still works.** `{base}{reverse('directory:compatibility')}` "
        f"lists the projects we ran on Bend {BEND_VERSION}, with a dated result for each. We have "
        "not tested a project that is missing from that page.",
        "- **Cite the sources.** When you describe a project, link its page here and the "
        "repository or original post that page links to.",
        "- **A missing project has not been reviewed.** Say that, not that it is not written "
        "in Bend 2.",
        "- **Bend 2, not Bend 1.** The directory and its guides cover Bend 2. Code written for "
        "Bend 1 does not run unchanged; the blog has a guide to the differences.",
        "- **Sponsors are not listings.** Sponsor links appear in a labelled Sponsors block and "
        "are paid placements, separate from the reviewed projects.",
        "- **Do not submit for a person without asking.** A person reviews every submission. "
        "Give the person the submit link instead.",
        "- **Stay out of `/api/` and `/admin/`.** robots.txt disallows both and they need a key.",
        "",
        "## Pages",
        "",
        link("Projects", reverse("directory:index"), "the directory with search and filters"),
        link(
            "Guides", reverse("blog_posts"), "tested Bend 2 tutorials and guides, grouped by task"
        ),
        link(
            "Compatibility",
            reverse("directory:compatibility"),
            f"which listed projects work on Bend {BEND_VERSION}",
        ),
        link("Submit a build", reverse("directory:submit"), "the form for people"),
        link(
            "Newsletter",
            reverse("directory:newsletter"),
            "new Bend 2 projects by email, with past issues",
        ),
        "",
        "## Optional",
        "",
        link("Sitemap", reverse("directory:sitemap"), "every public page, including each project"),
        link("Sponsor the directory", reverse("directory:sponsor"), "paid sponsorship"),
        link("Privacy", reverse("privacy_policy")),
        link("Terms", reverse("terms_of_service")),
        f"- [Source code]({SOURCE_URL}): the code that runs this site",
    ]
    return "\n".join(lines) + "\n"
