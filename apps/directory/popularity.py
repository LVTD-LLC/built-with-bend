"""Bounded, public GitHub metadata refresh. No requests run in a page view."""

import re
from datetime import datetime, timedelta
from urllib.parse import urlsplit

import httpx
from django.core.cache import cache
from django.db.models import F, Q
from django.utils import timezone

from .models import Project


def github_repository(project):
    urls = [project.repository_url, project.canonical_url]
    urls.extend(link.url for link in project.sources.all() if link.kind == "github")
    for url in urls:
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or parsed.hostname not in (
            "github.com",
            "www.github.com",
        ):
            continue
        parts = parsed.path.strip("/").split("/")
        if len(parts) < 2:
            continue
        owner, repo = parts[:2]
        repo = repo.removesuffix(".git")
        if all(
            re.fullmatch(r"[A-Za-z0-9_.-]+", part) and part not in (".", "..")
            for part in (owner, repo)
        ):
            return f"{owner}/{repo}"
    return None


# GitHub answers this when a license file exists but matches no known license.
UNRECOGNIZED_LICENSE = "NOASSERTION"
# A repository that keeps failing to refresh is probably gone, so its facts expire.
FACTS_EXPIRE_AFTER = timedelta(days=7)


def repository_facts(data):
    """The fields shown on a listing, from one GitHub repository response."""
    pushed_at = data.get("pushed_at")
    return {
        "github_pushed_at": datetime.fromisoformat(pushed_at) if pushed_at else None,
        "github_license": ((data.get("license") or {}).get("spdx_id") or "")[:60],
        "github_archived": data.get("archived") is True,
    }


def has_current_facts(project):
    """Only for a link to a whole repository: a folder or an old commit has other dates."""
    parsed = urlsplit(project.repository_url)
    return bool(
        project.github_pushed_at
        and project.github_stars_checked_at
        and timezone.now() - project.github_stars_checked_at < FACTS_EXPIRE_AFTER
        and parsed.hostname in ("github.com", "www.github.com")
        and len(parsed.path.strip("/").split("/")) == 2
    )


def refresh_github_stars(limit=30):
    """Refresh stars and repository facts for up to 30 stale projects hourly.

    Last known values stay in place on errors.
    """
    if not cache.add("directory:github-refresh", True, timeout=600):
        return {"updated": 0, "failed": 0, "locked": True}
    updated = failed = 0
    try:
        cutoff = timezone.now() - timedelta(days=1)
        candidates = (
            Project.objects.filter(status=Project.Status.PUBLISHED)
            .filter(
                Q(github_stars_checked_at__isnull=True)
                | Q(github_stars_checked_at__lt=cutoff)
                | Q(github_pushed_at__isnull=True)
            )
            .prefetch_related("sources")
            .order_by(F("github_stars_checked_at").asc(nulls_first=True), "pk")
        )
        attempts = 0
        with httpx.Client(
            timeout=8,
            follow_redirects=False,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "BuiltWithBend-catalog",
            },
        ) as client:
            for project in candidates.iterator(chunk_size=100):
                repo = github_repository(project)
                if not repo:
                    continue
                if attempts >= min(max(limit, 1), 30):
                    break
                attempts += 1
                try:
                    response = client.get(f"https://api.github.com/repos/{repo}")
                    # A renamed repository answers with its numeric address on the same host.
                    moved_to = response.headers.get("location", "")
                    if response.status_code == 301 and re.fullmatch(
                        r"https://api\.github\.com/repositories/\d+", moved_to
                    ):
                        response = client.get(moved_to)
                    if response.status_code in (403, 429):
                        failed += 1
                        break  # Respect GitHub's rate limit; next scheduled run retries.
                    response.raise_for_status()
                    data = response.json()
                    stars = data["stargazers_count"]
                    if type(stars) is not int or not 0 <= stars <= 2147483647:
                        raise ValueError("Invalid star count")
                    facts = repository_facts(data)
                except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
                    failed += 1
                    continue
                Project.objects.filter(pk=project.pk).update(
                    github_stars=stars,
                    github_stars_checked_at=timezone.now(),
                    **facts,
                )
                updated += 1
        return {"updated": updated, "failed": failed}
    finally:
        cache.delete("directory:github-refresh")
