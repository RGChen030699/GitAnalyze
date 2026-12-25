"""Keep database data transfer small: Neon's Free plan allows 5 GB a month (issue #62)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
import responses
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from github_client import GitHubClient
from repositories.ingest import refresh_details, upsert_repository
from repositories.management.commands.refresh_trending import Command as TrendingCommand
from repositories.models import Repository
from repositories.trending import WEEKLY_ALL, apply_ranks

from tests.test_refresh_rankings import load, mock_details

NOW = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
HEAVY = ("raw", "releases", "health", "ai")
_ids = iter(range(900_000, 1_000_000))


def make_repo(full_name: str, **overrides: Any) -> Repository:
    fields: dict[str, Any] = {
        "github_id": next(_ids),
        "full_name": full_name,
        "owner_login": full_name.split("/")[0],
        "owner_type": "Organization",
        "archived": False,
        "stargazers_count": 100,
        "forks_count": 1,
        "open_issues_count": 1,
        "source": "/search/repositories",
        "fetched_at": NOW,
        "ranked_at": NOW,
        "raw": {"default_branch": "main", "big": "x" * 1000},
        "releases": [
            {
                "tag_name": "v1",
                "published_at": "2026-12-01T00:00:00Z",
                "draft": False,
                "prerelease": False,
            }
        ],
        "health": {"commits": {"data": []}},
        "ai": {"has_ai": True, "skills": [], "agent_files": []},
    }
    return Repository.objects.create(**{**fields, **overrides})


def read_columns(queries: CaptureQueriesContext) -> str:
    """Every column a SELECT on the repository table asked for."""
    return " ".join(
        query["sql"].split(" FROM ")[0]
        for query in queries.captured_queries
        if query["sql"].lstrip().upper().startswith("SELECT") and '"repository"' in query["sql"]
    )


def assert_not_read(queries: CaptureQueriesContext, columns: tuple[str, ...]) -> None:
    selected = read_columns(queries)
    for column in columns:
        assert f'"repository"."{column}"' not in selected, f"{column} was read"


@pytest.mark.django_db
def test_E1_rankings_never_read_raw_releases_or_health(client: Client) -> None:
    make_repo("a/one")

    with CaptureQueriesContext(connection) as queries:
        response = client.get("/api/rankings")

    assert response.status_code == 200
    assert response.json()["results"][0]["ai"] is True  # still served from the ai column
    assert_not_read(queries, ("raw", "releases", "health"))


@pytest.mark.django_db
def test_E2_rankings_are_cached_on_the_cdn(client: Client) -> None:
    make_repo("a/one")

    cache = client.get("/api/rankings")["Cache-Control"]

    assert "public" in cache
    assert "s-maxage=3600" in cache


@pytest.mark.django_db
def test_E2_rankings_error_is_not_cached(client: Client) -> None:
    response = client.get("/api/rankings", {"sort": "nonsense"})

    assert response.status_code == 400
    assert "s-maxage" not in response.get("Cache-Control", "")


@pytest.mark.django_db
def test_E2_repository_page_is_cached_on_the_cdn(
    client: Client, monkeypatch: pytest.MonkeyPatch, settings: Any
) -> None:
    settings.GITHUB_TOKEN = "test-token"
    monkeypatch.setattr("django.utils.timezone.now", lambda: NOW)
    make_repo(
        "pallets/flask",
        fetched_at=NOW - timedelta(hours=1),
        health_fetched_at=NOW - timedelta(hours=1),
        ai_fetched_at=NOW - timedelta(hours=1),
        health=None,  # nothing stored, and fresh, so opening it calls no one
        releases=None,
        ai=None,
    )

    response = client.get("/api/repos/pallets/flask")

    assert response.status_code == 200
    assert response["Cache-Control"] == (
        "public, max-age=0, s-maxage=600, stale-while-revalidate=600"
    )


@pytest.mark.django_db
def test_E2_repository_not_found_is_not_cached(
    client: Client, monkeypatch: pytest.MonkeyPatch, settings: Any
) -> None:
    settings.GITHUB_TOKEN = "test-token"
    with responses.RequestsMock() as mocked:
        mocked.get("https://api.github.com/repos/nobody/nothing", status=404, json={})
        response = client.get("/api/repos/nobody/nothing")

    assert response.status_code == 404
    assert "s-maxage" not in response.get("Cache-Control", "")


@pytest.mark.django_db
def test_E3_saving_a_repository_does_not_read_its_json_back() -> None:
    payload = load("repo.json")
    make_repo(payload["full_name"], github_id=payload["id"])

    with CaptureQueriesContext(connection) as queries:
        saved = upsert_repository(payload, "/search/repositories", NOW)

    assert saved.stargazers_count == payload["stargazers_count"]
    assert Repository.objects.get(pk=saved.pk).raw == payload
    assert_not_read(queries, HEAVY)


@pytest.mark.django_db
def test_E3_ai_scan_does_not_read_releases_or_health(
    monkeypatch: pytest.MonkeyPatch, settings: Any
) -> None:
    settings.GITHUB_TOKEN = "test-token"
    make_repo("a/one", ai_fetched_at=None)
    scanned: list[str] = []
    monkeypatch.setattr(
        "repositories.management.commands.refresh_ai.refresh_ai",
        lambda client, repo, now: scanned.append(repo.raw["default_branch"]),
    )

    with CaptureQueriesContext(connection) as queries:
        call_command("refresh_ai")

    assert scanned == ["main"]  # raw is still there for the default branch
    assert_not_read(queries, ("releases", "health"))


@pytest.mark.django_db
def test_E3_applying_trending_ranks_reads_only_rank_columns() -> None:
    repo = make_repo("a/one")

    with CaptureQueriesContext(connection) as queries:
        apply_ranks({WEEKLY_ALL: {repo.id: 1}}, NOW)

    repo.refresh_from_db()
    assert repo.trending == {WEEKLY_ALL: 1}
    assert_not_read(queries, HEAVY)


@pytest.mark.django_db
def test_E4_repository_page_reads_the_row_once(
    client: Client, monkeypatch: pytest.MonkeyPatch, settings: Any
) -> None:
    settings.GITHUB_TOKEN = "test-token"
    monkeypatch.setattr("django.utils.timezone.now", lambda: NOW)
    make_repo(
        "pallets/flask",
        fetched_at=NOW - timedelta(hours=1),
        health_fetched_at=NOW - timedelta(hours=1),
        ai_fetched_at=NOW - timedelta(hours=1),
        health=None,
        releases=None,
        ai=None,
    )

    with CaptureQueriesContext(connection) as queries:
        response = client.get("/api/repos/pallets/flask")

    assert response.status_code == 200
    raw_reads = [
        query
        for query in queries.captured_queries
        if '"repository"."raw"' in query["sql"].split(" FROM ")[0]
    ]
    assert len(raw_reads) == 1


@responses.activate
@pytest.mark.django_db
def test_E5_star_gains_read_only_week_dates_and_days(settings: Any) -> None:
    settings.GITHUB_TOKEN = "test-token"
    repo = make_repo("pallets/flask")
    mock_details("pallets/flask")
    client = GitHubClient(clock=lambda: NOW)

    with CaptureQueriesContext(connection) as queries:
        refresh_details(client, repo, NOW)

    repo.refresh_from_db()
    assert repo.weeks_12 is not None
    week_reads = " ".join(
        query["sql"].split(" FROM ")[0]
        for query in queries.captured_queries
        if query["sql"].lstrip().upper().startswith("SELECT") and '"star_week"' in query["sql"]
    )
    assert '"star_week"."week_start"' in week_reads
    assert '"star_week"."days"' in week_reads
    for column in ("source", "fetched_at", "stars_gained"):
        assert f'"star_week"."{column}"' not in week_reads, f"{column} was read"


@pytest.mark.django_db
def test_E6_trending_lookup_of_a_stored_repo_skips_large_json(settings: Any) -> None:
    settings.GITHUB_TOKEN = "test-token"
    stored = make_repo("pallets/flask", ranked_at=NOW - timedelta(hours=1))

    with CaptureQueriesContext(connection) as queries:
        repo, fetched, failed = TrendingCommand()._ensure(
            GitHubClient(clock=lambda: NOW), "Pallets/Flask", NOW
        )

    assert repo is not None and repo.pk == stored.pk
    assert (fetched, failed) == (False, False)
    assert_not_read(queries, HEAVY)
