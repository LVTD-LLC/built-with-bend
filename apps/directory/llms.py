"""/llms.txt: a plain-text map of the site for AI assistants (llmstxt.org layout).

Categories and guides come from the same sources as the sitemap, so a new one
appears here without an edit. Projects stay in the sitemap: there are hundreds.
"""

from django.db.models import Count
from django.urls import reverse

from built_with_bend.sitemaps import BlogSitemap, public_site_url

from .categories import CATEGORY_PAGES
from .models import Project

SOURCE_URL = "https://github.com/LVTD-LLC/built-with-bend"


def sentence(text):
    text = text.strip()
    return text if text.endswith((".", "?", "!")) else f"{text}."


def render_llms_txt():
    base = public_site_url()

    def link(title, path, description=""):
        suffix = f": {description}" if description else ""
        return f"- [{title}]({base}{path}){suffix}"

    counts = dict(
        Project.objects.filter(status=Project.Status.PUBLISHED)
        .values_list("category")
        .annotate(total=Count("id"))
        .order_by("category")
    )
    total = sum(counts.values())
    noun = "project" if total == 1 else "projects"
    lines = [
        "# Built with Bend",
        "",
        "> A hand-picked directory of apps, games, developer tools, libraries and research "
        "written in Bend 2. Each project page says what the project does, who made it and "
        "where its source or original post is.",
        "",
        f"The directory lists {total} {noun}. A person reviews each one before it is published. "
        "Listing is free. This is an independent site, not affiliated with the Bend team.",
        "",
        "## Directory",
        "",
        link(
            "All projects",
            reverse("directory:index"),
            "search by name, description or author; filter by category, source, GitHub stars "
            "and likes on X",
        ),
        link(
            "Project pages",
            reverse("directory:sitemap"),
            "one page per project at `/projects/{slug}/`, listed in the sitemap",
        ),
    ]
    categories = [page for page in CATEGORY_PAGES.values() if counts.get(page.value)]
    if categories:
        lines += ["", "## Categories", ""]
        lines += [
            link(page.heading, page.get_absolute_url(), page.description) for page in categories
        ]
    posts = BlogSitemap().items()
    if posts:
        lines += [
            "",
            "## Guides",
            "",
            link(
                "All guides", reverse("blog_posts"), "Bend 2 tutorials and guides, grouped by task"
            ),
        ]
        lines += [
            link(
                post.title,
                post.get_absolute_url(),
                f"{sentence(post.description)} Updated {post.updated_at:%Y-%m-%d}.",
            )
            for post in posts
        ]
    lines += [
        "",
        "## Optional",
        "",
        link(
            "Submit a build",
            reverse("directory:submit"),
            "a web form; a person reviews each submission before it is listed",
        ),
        link("Newsletter", reverse("directory:newsletter"), "new Bend 2 projects by email"),
        link(
            "Sponsor the directory",
            reverse("directory:sponsor"),
            "paid sponsorship; sponsors appear in a labelled Sponsors block",
        ),
        link("Sitemap", reverse("directory:sitemap"), "every public page"),
        link("Privacy", reverse("privacy_policy")),
        link("Terms", reverse("terms_of_service")),
        f"- [Source code]({SOURCE_URL}): the code that runs this site",
    ]
    return "\n".join(lines) + "\n"
