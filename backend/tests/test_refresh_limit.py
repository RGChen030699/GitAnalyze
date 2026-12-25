"""Refresh limit (OWASP A06 gap): each IP address gets 25 full refreshes per hour.

A full refresh is a repository lookup that sends the backend to GitHub: a repository not seen in
24 hours, or one whose health or AI panel is stale. Opening an up-to-date repository is free.
Over the limit, a stored repository is still served as it is; an unknown one gets a 429.
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from django.core.management import call_command
from django.db import OperationalError, ProgrammingError
from django.test import Client
from django.test.utils import override_settings
from repositories import views
from repositories.fetch import CACHE_TTL
from repositories.health_fetch import HEALTH_VERSION, VERSION_KEY
from repositories.models import RefreshCounter, Repository
from repositories.refresh_limit import REFRESH_LIMIT, client_key, prune_expired, take_refresh

NOW = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
LIMIT_TEXT = "Refresh limit reached: 25 full refreshes per hour. Try again in"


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

    def fake_fetch(
        client: Any, owner: str, name: str, now: datetime, cached: Any = None
    ) -> Repository:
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


def test_RL0_the_limit_is_25_full_refreshes_per_hour() -> None:
    assert REFRESH_LIMIT == 25


@pytest.mark.django_db
def test_RL1_the_refresh_after_the_limit_is_refused(client: Client, github: list[str]) -> None:
    for i in range(REFRESH_LIMIT):
        assert lookup(client, f"owner/new-{i}").status_code == 200

    over = lookup(client, f"owner/new-{REFRESH_LIMIT}")

    assert over.status_code == 429
    assert over.json()["detail"].startswith(LIMIT_TEXT)
    assert over.json()["detail"].endswith("minutes.")
    assert 0 < int(over["Retry-After"]) <= 3600
    assert len(github) == REFRESH_LIMIT  # the refused lookup never reached GitHub


@pytest.mark.django_db
def test_RL2_opening_up_to_date_repositories_is_unlimited(
    client: Client, github: list[str]
) -> None:
    make_repo("pallets/flask")

    for _ in range(REFRESH_LIMIT * 3):
        assert lookup(client, "pallets/flask").status_code == 200

    assert github == []
    assert RefreshCounter.objects.count() == 0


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
    for second in range(REFRESH_LIMIT):  # all within the first minute of the window
        take_refresh("key", NOW + timedelta(seconds=second))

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

    stored = RefreshCounter.objects.get().client

    assert "198.51.100.7" not in stored
    assert len(stored) == 64


def test_RL8_the_temporary_ip_probe_is_gone(client: Client) -> None:
    assert client.get("/api/_ip").status_code == 404


@pytest.mark.django_db
def test_RL9_one_counter_row_per_address_so_parallel_requests_queue_on_it(
    client: Client, github: list[str]
) -> None:
    # Review finding: count-then-insert let a parallel burst slip past. Each address now has one
    # unique row, locked (select_for_update) while it is checked and bumped.
    for i in range(REFRESH_LIMIT):
        lookup(client, f"owner/new-{i}")

    row = RefreshCounter.objects.get()
    assert row.count == REFRESH_LIMIT
    assert RefreshCounter._meta.get_field("client").unique


@pytest.mark.django_db
def test_RL10_ipv6_addresses_in_one_64_block_share_a_limit(
    client: Client, github: list[str]
) -> None:
    for i in range(REFRESH_LIMIT):
        lookup(client, f"owner/new-{i}", ip=f"2001:db8:aa:bb::{i + 1}")

    same_block = lookup(client, "owner/next", ip="2001:db8:aa:bb:ffff::9")
    other_block = lookup(client, "owner/other", ip="2001:db8:aa:cc::1")

    assert same_block.status_code == 429
    assert other_block.status_code == 200


def test_RL10_odd_header_values_share_one_key() -> None:
    assert client_key("not-an-ip") == client_key("also nonsense")
    assert client_key("198.51.100.7") != client_key("198.51.100.8")


@pytest.mark.django_db
def test_RL11_only_a_missing_table_switches_the_limit_off(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing_table(*args: object, **kwargs: object) -> None:
        raise ProgrammingError('relation "refresh_counter" does not exist')

    monkeypatch.setattr(RefreshCounter.objects, "get_or_create", missing_table)

    assert take_refresh("key", NOW) is None


@pytest.mark.django_db
def test_RL11_other_database_errors_are_not_swallowed(monkeypatch: pytest.MonkeyPatch) -> None:
    def connection_lost(*args: object, **kwargs: object) -> None:
        raise OperationalError("server closed the connection unexpectedly")

    monkeypatch.setattr(RefreshCounter.objects, "get_or_create", connection_lost)

    with pytest.raises(OperationalError):
        take_refresh("key", NOW)


@pytest.mark.django_db
def test_RL12_the_daily_job_deletes_expired_counters_only() -> None:
    take_refresh("old", NOW - timedelta(hours=2))
    take_refresh("current", NOW - timedelta(minutes=10))

    assert prune_expired(NOW) == 1
    assert list(RefreshCounter.objects.values_list("client", flat=True)) == ["current"]


@pytest.mark.django_db
def test_RL12_prune_command_runs_in_the_daily_workflow() -> None:
    take_refresh("old", NOW - timedelta(days=2))

    call_command("prune_refresh_counters")

    assert RefreshCounter.objects.count() == 0
    workflow = Path(__file__).resolve().parents[2] / ".github/workflows/refresh-rankings.yml"
    assert "manage.py prune_refresh_counters" in workflow.read_text()
