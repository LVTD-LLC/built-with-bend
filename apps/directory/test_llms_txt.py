import re

from django.test import TestCase, override_settings

from apps.pages.services import list_blog_posts

from .categories import CATEGORY_PAGES
from .models import Category, Project

SITE = "https://builtwithbend.example"
LINK = re.compile(r"^- \[[^\]]+\]\((https://[^)\s]+)\)(: .+)?$")


def publish(title, category):
    return Project.objects.create(
        title=title,
        description="A project.",
        category=category,
        canonical_url=f"https://example.com/{title.lower()}",
        status=Project.Status.PUBLISHED,
    )


@override_settings(SITE_URL=SITE)
class LlmsTxtTests(TestCase):
    def get(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
        self.assertEqual(response["Cache-Control"], "public, max-age=3600")
        return response.content.decode()

    def test_follows_the_llms_txt_layout(self):
        publish("One", Category.GAME)
        text = self.get()
        self.assertTrue(text.startswith("# Built with Bend\n\n> A hand-picked directory"))
        self.assertEqual(len(re.findall(r"^# ", text, flags=re.M)), 1)
        self.assertIn("The directory lists 1 project. ", text)
        headings = re.findall(r"^## (.+)$", text, flags=re.M)
        self.assertEqual(headings, ["Directory", "Categories", "Guides", "Optional"])
        # After the summary, every line is a heading or one link with an absolute URL.
        body = text[text.index("## Directory") :]
        for line in filter(None, body.splitlines()):
            if not line.startswith("## "):
                self.assertRegex(line, LINK)
        site_links = [
            url for url in re.findall(r"\]\((https://[^)]+)\)", text) if "github.com" not in url
        ]
        self.assertTrue(all(url.startswith(f"{SITE}/") for url in site_links))
        for path in ("/", "/sitemap.xml", "/submit/", "/newsletter/", "/sponsor/", "/blog/"):
            self.assertIn(f"]({SITE}{path})", text)

    def test_lists_only_categories_with_published_projects(self):
        publish("One", Category.GAME)
        Project.objects.create(
            title="Draft",
            description="A draft.",
            category=Category.TOOL,
            canonical_url="https://example.com/d",
        )
        publish("Misc", Category.OTHER)
        text = self.get()
        games = CATEGORY_PAGES[Category.GAME]
        self.assertIn(f"- [{games.heading}]({SITE}/category/games/): {games.description}\n", text)
        self.assertNotIn("/category/tools/", text)
        # "Other" has no page of its own, and drafts are not counted.
        self.assertNotIn("/category/other/", text)
        self.assertIn("The directory lists 2 projects. ", text)

    def test_lists_every_published_guide(self):
        text = self.get()
        posts = list_blog_posts()
        self.assertTrue(posts)
        for post in posts:
            self.assertIn(f"- [{post.title}]({SITE}/blog/{post.slug}): ", text)

    def test_every_footer_links_to_it(self):
        for path in ("/", "/submit/", "/blog/", "/privacy-policy"):
            self.assertContains(self.client.get(path), 'href="/llms.txt"', msg_prefix=path)
