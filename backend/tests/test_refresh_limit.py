"""Refresh limit (OWASP A06 gap): each IP address gets 5 full refreshes per hour.

A full refresh is a repository lookup that sends the backend to GitHub: a repository not seen in
24 hours, or one whose health or AI panel is stale. Opening an up-to-date repository is free.
Over the limit, a stored repository is still served as it is; an unknown one gets a 429.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from django.test import Client
from django.test.utils import override_settings
from repositories import views
from repositories.fetch import CACHE_TTL
from repositories.health_fetch import HEALTH_VERSION, VERSION_KEY
from repositories.models import RefreshAttempt, Repository
from repositories.refresh_limit import REFRESH_LIMIT, take_refresh

NOW = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
LIMIT_TEXT = "Refresh limit reached: 5 full refreshes per hour. Try again in"


def make_repo(full_name: str, age: timedelta = timedelta(hours=1)) -> Repository:
    at = NOW - age
    return Repository.objects.create(
        github_id=abs(hash(full_name)) % 10_000_000,
        full_name=full_name,
        owner_login=full_name.split("/")[0],
        owner_type="Organization",
        archived=False,
        stargazers_count=100,
        forks_count=1,
        open_issues_count=1,
        source=f"/repos/{full_name}",
        fetched_at=at,
        health_fetched_at=at,
        health={VERSION_KEY: HEALTH_VERSION},
        ai_fetched_at=at,
        raw={},
    )


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Stand-in for the GitHub fetch: records each full refresh instead of calling GitHub."""
    calls: list[str] = []

    def fake_fetch(client: Any, owner: str, name: str, now: datetime) -> Repository:
        # Like the real get_or_fetch: a repo fetched within 24 hours is served without GitHub.
        existing = Repository.objects.filter(full_name=f"{owner}/{name}").first()
        if existing is not None and now - existing.fetched_at < CACHE_TTL:
            return existing
        calls.append(f"{owner}/{name}")
        return existing or make_repo(f"{owner}/{name}", age=timedelta(0))

    monkeypatch.setattr(views, "get_or_fetch", fake_fetch)
    monkeypatch.setattr(views, "refresh_health", lambda client, repo, now: None)
    monkeypatch.setattr(views, "refresh_ai_quietly", lambda client, repo, now: None)
    monkeypatch.setattr(views.timezone, "now", lambda: NOW)
    return calls


def lookup(client: Client, full_name: str, ip: str = "198.51.100.7") -> Any:
    return client.get(f"/api/repos/{full_name}", REMOTE_ADDR=ip)


@pytest.mark.django_db
def test_RL1_sixth_full_refresh_in_an_hour_is_refused(client: Client, github: list[str]) -> None:
    for i in range(REFRESH_LIMIT):
        assert lookup(client, f"owner/new-{i}").status_code == 200

    sixth = lookup(client, "owner/new-5")

    assert sixth.status_code == 429
    assert sixth.json()["detail"].startswith(LIMIT_TEXT)
    assert sixth.json()["detail"].endswith("minutes.")
    assert 0 < int(sixth["Retry-After"]) <= 3600
    assert len(github) == REFRESH_LIMIT  # the refused lookup never reached GitHub


@pytest.mark.django_db
def test_RL2_opening_up_to_date_repositories_is_unlimited(
    client: Client, github: list[str]
) -> None:
    make_repo("pallets/flask")

    for _ in range(REFRESH_LIMIT * 3):
        assert lookup(client, "pallets/flask").status_code == 200

    assert github == []
    assert RefreshAttempt.objects.count() == 0


@pytest.mark.django_db
def test_RL3_over_the_limit_a_stored_repository_is_served_as_it_is(
    client: Client, github: list[str]
) -> None:
    make_repo("psf/requests", age=timedelta(days=3))
    for i in range(REFRESH_LIMIT):
        lookup(client, f"owner/new-{i}")

    response = lookup(client, "psf/requests")

    assert response.status_code == 200
    assert response.json()["full_name"] == "psf/requests"
    assert "psf/requests" not in github


@pytest.mark.django_db
def test_RL4_the_limit_is_per_address(client: Client, github: list[str]) -> None:
    for i in range(REFRESH_LIMIT):
        lookup(client, f"owner/new-{i}", ip="198.51.100.7")

    assert lookup(client, "owner/other", ip="203.0.113.20").status_code == 200


@pytest.mark.django_db
def test_RL5_an_hour_later_the_address_can_refresh_again() -> None:
    for _ in range(REFRESH_LIMIT):
        assert take_refresh("key", NOW) is None

    assert take_refresh("key", NOW + timedelta(minutes=59)) is not None
    assert take_refresh("key", NOW + timedelta(hours=1, seconds=1)) is None


@pytest.mark.django_db
def test_RL5_wait_counts_down_to_the_oldest_refresh_leaving_the_window() -> None:
    for minute in range(REFRESH_LIMIT):
        take_refresh("key", NOW + timedelta(minutes=minute))

    assert take_refresh("key", NOW + timedelta(minutes=10)) == 50 * 60


@pytest.mark.django_db
@override_settings(TRUST_X_REAL_IP=True)
def test_RL6_on_vercel_the_address_comes_from_x_real_ip(client: Client, github: list[str]) -> None:
    for i in range(REFRESH_LIMIT):
        client.get(f"/api/repos/owner/new-{i}", HTTP_X_REAL_IP="192.0.2.1", REMOTE_ADDR="10.0.0.1")

    other_visitor = client.get(
        "/api/repos/owner/x", HTTP_X_REAL_IP="192.0.2.2", REMOTE_ADDR="10.0.0.1"
    )
    same_visitor = client.get(
        "/api/repos/owner/y", HTTP_X_REAL_IP="192.0.2.1", REMOTE_ADDR="10.0.0.9"
    )

    assert other_visitor.status_code == 200
    assert same_visitor.status_code == 429


@pytest.mark.django_db
@override_settings(TRUST_X_REAL_IP=False)
def test_RL6_off_vercel_a_spoofed_x_real_ip_is_ignored(client: Client, github: list[str]) -> None:
    for i in range(REFRESH_LIMIT):
        client.get(
            f"/api/repos/owner/new-{i}", HTTP_X_REAL_IP=f"192.0.2.{i}", REMOTE_ADDR="10.0.0.1"
        )

    assert client.get("/api/repos/owner/z", REMOTE_ADDR="10.0.0.1").status_code == 429


@pytest.mark.django_db
def test_RL7_addresses_are_stored_only_as_a_keyed_hash(client: Client, github: list[str]) -> None:
    lookup(client, "owner/new-0", ip="198.51.100.7")

    stored = RefreshAttempt.objects.get().client

    assert "198.51.100.7" not in stored
    assert len(stored) == 64


def test_RL8_the_temporary_ip_probe_is_gone(client: Client) -> None:
    assert client.get("/api/_ip").status_code == 404
