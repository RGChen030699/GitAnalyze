"""Admin "Run full refresh now" (FR): a maintainer starts the daily refresh workflow on GitHub
Actions. Visitors can't, it won't start while one is running or within an hour of the last, and
it explains itself when it isn't set up. CI never calls GitHub: responses mocks the API."""

import html
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import responses
import yaml
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.test import Client
from django.test.utils import override_settings
from repositories import full_refresh

NOW = datetime(2026, 12, 16, 15, 0, tzinfo=UTC)
REPO = "RGChen030699/GitAnalyze"
RUNS_URL = f"https://api.github.com/repos/{REPO}/actions/workflows/refresh-rankings.yml/runs"
DISPATCH_URL = (
    f"https://api.github.com/repos/{REPO}/actions/workflows/refresh-rankings.yml/dispatches"
)
VIEW = "/admin/repositories/repository/full-refresh/"
CHANGELIST = "/admin/repositories/repository/"
ROOT = Path(__file__).resolve().parents[2]


def run(status: str, started: datetime) -> dict[str, str]:
    return {
        "status": status,
        "created_at": started.isoformat().replace("+00:00", "Z"),
        "html_url": f"https://github.com/{REPO}/actions/runs/1",
    }


def mock_runs(*runs: dict[str, str]) -> None:
    responses.add(responses.GET, RUNS_URL, json={"workflow_runs": list(runs)}, status=200)


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(full_refresh.timezone, "now", lambda: NOW)


@pytest.fixture
def maintainer(client: Client) -> Client:
    client.force_login(User.objects.create_superuser("yue", "y@example.com", "a-long-test-pass"))
    return client


def flash(response: object, client: Client) -> list[str]:
    """Messages as a browser shows them (messages with a link are HTML-escaped)."""
    return [html.unescape(str(m)) for m in get_messages(response.wsgi_request)]  # type: ignore[attr-defined]


@pytest.mark.django_db
@responses.activate
def test_FR1_visitors_cannot_start_a_full_refresh(client: Client) -> None:
    response = client.post(VIEW)

    assert response.status_code == 302
    assert response["Location"].startswith("/admin/login/")
    assert len(responses.calls) == 0


@pytest.mark.django_db
@responses.activate
@override_settings(GITHUB_DISPATCH_TOKEN="test-token")
def test_FR2_a_maintainer_starts_the_daily_refresh_workflow(maintainer: Client) -> None:
    mock_runs(run("completed", NOW - timedelta(hours=6)))
    responses.add(responses.POST, DISPATCH_URL, status=204)

    response = maintainer.post(VIEW)

    assert response.status_code == 302
    assert response["Location"] == CHANGELIST
    dispatch = responses.calls[-1].request
    assert dispatch.url == DISPATCH_URL
    assert dispatch.headers["Authorization"] == "Bearer test-token"
    assert json.loads(dispatch.body or b"{}") == {"ref": "main"}  # type: ignore[arg-type]
    assert any("Full refresh started" in m for m in flash(response, maintainer))


@pytest.mark.django_db
@responses.activate
@override_settings(GITHUB_DISPATCH_TOKEN="test-token")
def test_FR3_no_second_refresh_while_one_is_running(maintainer: Client) -> None:
    mock_runs(run("in_progress", NOW - timedelta(minutes=20)))

    response = maintainer.post(VIEW)

    assert all(call.request.method == "GET" for call in responses.calls)
    assert any("already running" in m for m in flash(response, maintainer))


@pytest.mark.django_db
@responses.activate
@override_settings(GITHUB_DISPATCH_TOKEN="test-token")
def test_FR4_no_refresh_within_an_hour_of_the_last_one(maintainer: Client) -> None:
    mock_runs(run("completed", NOW - timedelta(minutes=40)))

    response = maintainer.post(VIEW)

    assert all(call.request.method == "GET" for call in responses.calls)
    assert any("Try again in 20 minutes" in m for m in flash(response, maintainer))


@pytest.mark.django_db
@responses.activate
@override_settings(GITHUB_DISPATCH_TOKEN="")
def test_FR5_without_a_token_it_says_how_to_set_it_up(maintainer: Client) -> None:
    response = maintainer.post(VIEW)

    assert len(responses.calls) == 0
    assert any("GITHUB_DISPATCH_TOKEN" in m for m in flash(response, maintainer))


@pytest.mark.django_db
@responses.activate
@override_settings(GITHUB_DISPATCH_TOKEN="test-token")
def test_FR6_a_github_refusal_is_reported_not_crashed(maintainer: Client) -> None:
    mock_runs()
    responses.add(responses.POST, DISPATCH_URL, json={"message": "Bad credentials"}, status=401)

    response = maintainer.post(VIEW)

    assert response.status_code == 302
    assert any("GitHub didn't start the refresh" in m for m in flash(response, maintainer))


@pytest.mark.django_db
def test_FR7_only_post_starts_a_refresh(maintainer: Client) -> None:
    assert maintainer.get(VIEW).status_code == 405


@pytest.mark.django_db
def test_FR8_the_watch_list_shows_the_button_to_maintainers(maintainer: Client) -> None:
    html = maintainer.get(CHANGELIST).content.decode()

    assert "Run full refresh now" in html
    assert f'action="{VIEW}"' in html
    assert "csrfmiddlewaretoken" in html


def test_FR9_the_workflow_can_be_started_by_hand() -> None:
    workflow = yaml.safe_load((ROOT / ".github/workflows/refresh-rankings.yml").read_text())

    assert "workflow_dispatch" in workflow[True]  # PyYAML reads the "on:" key as True
