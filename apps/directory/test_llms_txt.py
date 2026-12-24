import re

from django.test import TestCase, override_settings

from .models import Category, Project, SourceKind

SITE = "https://builtwithbend.example"
LINK = re.compile(r"^- \[[^\]]+\]\((https://[^)\s]+)\)(: .+)?$")


def publish(title, category, **fields):
    return Project.objects.create(
        title=title,
        description="A project.",
        category=category,
        canonical_url=f"https://example.com/{title.lower()}",
        status=Project.Status.PUBLISHED,
        **fields,
    )


@override_settings(SITE_URL=SITE)
class LlmsTxtTests(TestCase):
    def get(self):
        response = self.client.get("/llms.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
        self.assertEqual(response["Cache-Control"], "public, max-age=3600")
        return response.content.decode()

    def test_teaches_agents_how_to_use_the_site_before_any_link_section(self):
        publish("One", Category.GAME)
        Project.objects.create(
            title="Draft",
            description="A draft.",
            category=Category.TOOL,
            canonical_url="https://example.com/d",
        )
        text = self.get()
        self.assertTrue(text.startswith("# Built with Bend\n\n> A hand-picked directory"))
        self.assertEqual(len(re.findall(r"^# ", text, flags=re.M)), 1)
        # Drafts are not counted.
        self.assertIn("The directory lists 1 project. ", text)
        self.assertLess(text.index("How to use it as an agent:"), text.index("\n## "))
        self.assertEqual(re.findall(r"^## (.+)$", text, flags=re.M), ["Pages", "Optional"])
        self.assertIn(f"Request `{SITE}/?q=...` and read the HTML", text)
        self.assertIn(f"`{SITE}/projects/{{slug}}/`", text)
        for value in [*Category.values, *SourceKind.values, "newest", "stars", "likes"]:
            self.assertIn(f"`{value}`", text)
        # It lists no projects.
        self.assertNotIn("/projects/one", text)
        # Under a heading, every line is one link with an absolute URL.
        body = text[text.index("## Pages") :]
        for line in filter(None, body.splitlines()):
            if not line.startswith("## "):
                self.assertRegex(line, LINK)
        for path in ("/", "/sitemap.xml", "/submit/", "/newsletter/", "/sponsor/", "/blog/"):
            self.assertIn(f"]({SITE}{path})", text)

    def test_the_documented_filters_are_the_ones_the_directory_honours(self):
        publish("Popular", Category.GAME, github_stars=500, x_likes=40, author="Ada")
        publish("Quiet", Category.TOOL, github_stars=2)
        self.get()

        def titles(query):
            html = self.client.get(f"/?{query}").content.decode()
            return [title for title in ("Popular", "Quiet") if f">{title}<" in html]

        self.assertEqual(titles("q=ada"), ["Popular"])
        self.assertEqual(titles("category=tools"), ["Quiet"])
        self.assertEqual(titles("min_stars=100"), ["Popular"])
        self.assertEqual(titles("min_likes=10"), ["Popular"])
        self.assertEqual(titles("sort=stars&category=nonsense"), ["Popular", "Quiet"])

    def test_every_footer_links_to_it(self):
        for path in ("/", "/submit/", "/blog/", "/privacy-policy"):
            self.assertContains(self.client.get(path), 'href="/llms.txt"', msg_prefix=path)
