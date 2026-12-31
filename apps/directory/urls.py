from django.contrib.sitemaps.views import sitemap
from django.urls import path

from apps.core import sponsorship_views
from built_with_bend.sitemaps import BlogSitemap, DocumentationSitemap

from . import newsletter, views
from .sitemaps import CategorySitemap, PageSitemap, ProjectSitemap

app_name = "directory"
urlpatterns = [
    path(
        "sitemap.xml",
        sitemap,
        {
            "sitemaps": {
                "pages": PageSitemap,
                "categories": CategorySitemap,
                "projects": ProjectSitemap,
                "blog": BlogSitemap,
                "docs": DocumentationSitemap,
            }
        },
        name="sitemap",
    ),
    path("", views.index, name="index"),
    path("category/<slug:category>/", views.category, name="category"),
    path("compatibility/", views.compatibility, name="compatibility"),
    path("newsletter/", newsletter.subscribe, name="newsletter"),
    path("newsletter/thanks/", newsletter.thanks, name="newsletter_thanks"),
    path("sponsor/", sponsorship_views.sponsor, name="sponsor"),
    path("sponsor/thanks/", sponsorship_views.sponsor_success, name="sponsor_success"),
    path("sponsor/webhook/", sponsorship_views.sponsor_webhook, name="sponsor_webhook"),
    path("submit/", views.submit, name="submit"),
    path("submitted/", views.submitted, name="submitted"),
    path("projects/<uuid:pk>/", views.legacy_detail, name="legacy_project"),
    path("projects/<slug:slug>/og.png", views.project_image, name="project_image"),
    path("projects/<slug:slug>/", views.detail, name="project"),
    path("health/", views.health, name="health"),
    path("health/workers/", views.worker_health, name="worker_health"),
    path("robots.txt", views.robots),
    path("llms.txt", views.llms_txt, name="llms_txt"),
]
