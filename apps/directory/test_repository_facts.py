from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import httpx
import pytest
from django.core.cache import cache
from django.utils import timezone

from .models import Project
from .popularity import refresh_github_stars

pytestmark = pytest.mark.django_db
REPOSITORY = "https://github.com/maker/tool"


@pytest.fixture(autouse=True)
def free_refresh_lock():
    cache.delete("directory:github-refresh")
    yield
    cache.delete("directory:github-refresh")


def listing(**overrides):
    return Project.objects.create(
        **{
            "title": "Tool",
            "description": "A Bend 2 tool.",
            "repository_url": REPOSITORY,
            "canonical_url": REPOSITORY,
            "status": Project.Status.PUBLISHED,
            "published_at": datetime(2026, 11, 1, tzinfo=UTC),
            "github_stars": 3,
            "github_stars_checked_at": timezone.now(),
            "github_pushed_at": datetime(2026, 12, 30, 15, 57, tzinfo=UTC),
            "github_license": "MIT",
            **overrides,
        }
    )


def refresh(data, status=200):
    response = httpx.Response(
        status, json=data, request=httpx.Request("GET", "https://api.github.com")
    )
    with patch("apps.directory.popularity.httpx.Client") as client:
        client.return_value.__enter__.return_value.get.return_value = response
        return refresh_github_stars()


def page(client, project):
    return client.get(project.get_absolute_url()).content.decode()


def test_refresh_saves_facts_and_fills_listings_that_have_none():
    project = listing(github_pushed_at=None, github_license="")
    result = refresh(
        {
            "stargazers_count": 9,
            "pushed_at": "2026-12-31T22:40:10Z",
            "license": {"spdx_id": "Apache-2.0"},
            "archived": True,
        }
    )
    assert result["updated"] == 1
    project.refresh_from_db()
    assert project.github_pushed_at == datetime(2026, 12, 31, 22, 40, 10, tzinfo=UTC)
    assert (project.github_license, project.github_archived) == ("Apache-2.0", True)
    assert refresh({})["updated"] == 0


@pytest.mark.parametrize(
    ("location", "updated"),
    [
        ("https://api.github.com/repositories/42", 1),
        ("https://api.github.com.evil.example/repositories/42", 0),
    ],
)
def test_renamed_repositories_are_followed_only_on_github(location, updated):
    project = listing(github_pushed_at=None)
    request = httpx.Request("GET", "https://api.github.com")
    moved = httpx.Response(301, headers={"location": location}, request=request)
    found = httpx.Response(
        200, json={"stargazers_count": 5, "pushed_at": "2026-12-31T22:40:10Z"}, request=request
    )
    with patch("apps.directory.popularity.httpx.Client") as client:
        get = client.return_value.__enter__.return_value.get
        get.side_effect = [moved, found]
        assert refresh_github_stars()["updated"] == updated
    assert get.call_count == 1 + updated
    project.refresh_from_db()
    assert project.github_stars == (5 if updated else 3)


@pytest.mark.parametrize(
    "data", [{}, {"stargazers_count": 9, "pushed_at": "yesterday"}, [], {"stargazers_count": "9"}]
)
def test_a_bad_answer_keeps_the_last_known_facts(data):
    stale = timezone.now() - timedelta(days=2)
    project = listing(github_stars_checked_at=stale)
    assert refresh(data)["failed"] == 1
    project.refresh_from_db()
    assert (project.github_stars, project.github_license) == (3, "MIT")
    assert project.github_stars_checked_at == stale


def test_listing_shows_date_and_license(client):
    html = page(client, listing())
    assert 'Repository last updated <time datetime="2026-12-30">December 30, 2026</time>' in html
    assert "MIT license" in html


def test_listing_explains_missing_and_unusual_licenses(client):
    assert "GitHub shows no license" in page(client, listing(github_license=""))
    Project.objects.all().delete()
    html = page(client, listing(github_license="NOASSERTION"))
    assert "See the repository for its license" in html
    assert "NOASSERTION" not in html


def test_listing_says_when_the_repository_is_archived(client):
    html = page(client, listing(github_archived=True))
    assert "The author has archived this repository. Last updated" in html


@pytest.mark.parametrize(
    "overrides",
    [
        {"github_pushed_at": None},
        {"github_stars_checked_at": None},
        {"github_stars_checked_at": timezone.now() - timedelta(days=8)},
        {"repository_url": ""},
        {"repository_url": f"{REPOSITORY}/tree/main/packages/one"},
        {"repository_url": "https://example.com/maker/tool"},
    ],
)
def test_facts_are_hidden_when_they_would_mislead(client, overrides):
    assert "repository-facts" not in page(client, listing(**overrides))
