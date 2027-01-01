from django.contrib.sitemaps import Sitemap
from django.db.models import Max
from django.urls import reverse

from built_with_bend.sitemaps import ConfiguredSitemapMixin

from .categories import CATEGORY_PAGES
from .compatibility import COMPATIBILITY_UPDATED_AT, compatibility_result
from .discovery import (
    BEND2_DISCOVERY_ADDED_AT,
    BEND2_DISCOVERY_UPDATED_AT,
    has_bend2_discovery,
)
from .editorial import (
    ADVENT_GUIDE_ADDED_AT,
    BENDO_FIRST_USE_ADDED_AT,
    BROWSER_EXERCISE_ADDED_AT,
    CLI_GUIDE_ADDED_AT,
    DATABASE_GUIDE_ADDED_AT,
    EDITOR_GUIDE_ADDED_AT,
    EDITOR_GUIDE_PROJECTS,
    EZMCP_FIRST_USE_ADDED_AT,
    HTTP_SERVER_DEMO_ADDED_AT,
    JAVASCRIPT_GUIDE_ADDED_AT,
    JENDHUB_DESTINATIONS_RESTORED_AT,
    JSON_GUIDE_ADDED_AT,
    KNOT_FIRST_USE_ADDED_AT,
    KNOT_RELEASE_CORRECTED_AT,
    MOVED_SOURCES_CORRECTED_AT,
    MYLSM_SOURCE_PATH_ADDED_AT,
    NEOVIM_FIRST_USE_ADDED_AT,
    PACKAGE_GUIDE_ADDED_AT,
    RENAMED_SOURCES_CORRECTED_AT,
    SOURCES_REFRESHED_AT,
    TLA_GUIDE_ADDED_AT,
    VERIFICATION_GUIDE_CHECKED_AT,
    has_advent_guide,
    has_bendo_first_use,
    has_browser_exercise,
    has_cli_guide,
    has_database_guide,
    has_ezmcp_first_use,
    has_http_server_note,
    has_javascript_guide,
    has_jendhub_destinations,
    has_json_guide,
    has_knot_first_use,
    has_moved_sources,
    has_mylsm_correction,
    has_neovim_first_use,
    has_package_guide,
    has_refreshed_sources,
    has_renamed_source_correction,
    has_tested_note,
    has_tla_guide,
    has_verification_guide,
    tested_note_checked_at,
)
from .models import Project


class ProjectSitemap(ConfiguredSitemapMixin, Sitemap):
    protocol = "https"
    changefreq = "weekly"

    def items(self):
        return Project.objects.filter(status=Project.Status.PUBLISHED)

    def lastmod(self, obj):
        content_date = self.content_lastmod(obj)
        result = compatibility_result(obj)
        if result:
            content_date = max(filter(None, (content_date, result.checked_at)))
        if has_bend2_discovery(obj):
            checked_at = BEND2_DISCOVERY_UPDATED_AT.get(obj.slug, BEND2_DISCOVERY_ADDED_AT)
            return max(content_date, checked_at) if content_date else checked_at
        return content_date

    def content_lastmod(self, obj):
        for applies, checked_at in (
            (has_moved_sources, MOVED_SOURCES_CORRECTED_AT),
            (has_database_guide, DATABASE_GUIDE_ADDED_AT),
            (has_tested_note, tested_note_checked_at(obj)),
            (has_refreshed_sources, SOURCES_REFRESHED_AT),
            (has_mylsm_correction, MYLSM_SOURCE_PATH_ADDED_AT),
            (has_ezmcp_first_use, EZMCP_FIRST_USE_ADDED_AT),
            (has_bendo_first_use, BENDO_FIRST_USE_ADDED_AT),
            (has_knot_first_use, KNOT_FIRST_USE_ADDED_AT),
            (has_neovim_first_use, NEOVIM_FIRST_USE_ADDED_AT),
            (has_tla_guide, TLA_GUIDE_ADDED_AT),
            (has_verification_guide, VERIFICATION_GUIDE_CHECKED_AT),
            (has_javascript_guide, JAVASCRIPT_GUIDE_ADDED_AT),
            (has_advent_guide, ADVENT_GUIDE_ADDED_AT),
            (has_json_guide, JSON_GUIDE_ADDED_AT),
            (has_cli_guide, CLI_GUIDE_ADDED_AT),
            (has_renamed_source_correction, RENAMED_SOURCES_CORRECTED_AT),
        ):
            if applies(obj):
                return max(obj.published_at, checked_at) if obj.published_at else checked_at
        if has_browser_exercise(obj):
            return (
                max(obj.published_at, BROWSER_EXERCISE_ADDED_AT)
                if obj.published_at
                else BROWSER_EXERCISE_ADDED_AT
            )
        if has_package_guide(obj):
            return (
                max(obj.published_at, PACKAGE_GUIDE_ADDED_AT)
                if obj.published_at
                else PACKAGE_GUIDE_ADDED_AT
            )
        if has_jendhub_destinations(obj):
            return (
                max(obj.published_at, JENDHUB_DESTINATIONS_RESTORED_AT)
                if obj.published_at
                else JENDHUB_DESTINATIONS_RESTORED_AT
            )
        if has_http_server_note(obj):
            return (
                max(obj.published_at, HTTP_SERVER_DEMO_ADDED_AT)
                if obj.published_at
                else HTTP_SERVER_DEMO_ADDED_AT
            )
        if obj.slug == "knot":
            return (
                max(obj.published_at, KNOT_RELEASE_CORRECTED_AT)
                if obj.published_at
                else KNOT_RELEASE_CORRECTED_AT
            )
        if obj.slug in EDITOR_GUIDE_PROJECTS:
            return (
                max(obj.published_at, EDITOR_GUIDE_ADDED_AT)
                if obj.published_at
                else EDITOR_GUIDE_ADDED_AT
            )
        return obj.published_at


class PageSitemap(ConfiguredSitemapMixin, Sitemap):
    protocol = "https"
    changefreq = "weekly"

    def items(self):
        return [
            "directory:index",
            "directory:compatibility",
            "directory:submit",
            "directory:newsletter",
            "blog_posts",
        ]

    def location(self, item):
        return reverse(item)

    def lastmod(self, item):
        # The other pages have no content date of their own.
        return COMPATIBILITY_UPDATED_AT if item == "directory:compatibility" else None


class CategorySitemap(ConfiguredSitemapMixin, Sitemap):
    protocol = "https"
    changefreq = "weekly"

    def items(self):
        latest = dict(
            Project.objects.filter(status=Project.Status.PUBLISHED)
            .values_list("category")
            .annotate(latest=Max("published_at"))
            .order_by("category")
        )
        return [
            (page, latest[page.value]) for page in CATEGORY_PAGES.values() if page.value in latest
        ]

    def location(self, item):
        return item[0].get_absolute_url()

    def lastmod(self, item):
        # The list changes when a project of this type is published.
        return item[1]
