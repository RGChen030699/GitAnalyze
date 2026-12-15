"""Maintainer-only authentication (docs/plans/admin-auth.md): the dashboard stays public; a
Django admin behind a login lets the team manage the watch list."""

import json
import runpy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from django.contrib.auth.models import User
from django.test import Client
from django.utils import timezone
from repositories.models import Repository

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)
REPO_ROOT = Path(__file__).resolve().parents[2]
CHANGELIST = "/admin/repositories/repository/"


def make_repo(full_name: str, **overrides: Any) -> Repository:
    fields: dict[str, Any] = {
        "github_id": abs(hash(full_name)) % 10_000_000,
        "full_name": full_name,
        "owner_login": full_name.split("/")[0],
        "owner_type": "Organization",
        "archived": False,
        "stargazers_count": 100,
        "forks_count": 1,
        "open_issues_count": 1,
        "source": f"/repos/{full_name}",
        "fetched_at": NOW - timedelta(hours=2),
        "health_fetched_at": NOW - timedelta(hours=2),
        "ai_fetched_at": NOW - timedelta(hours=2),
        "ranked_at": NOW - timedelta(hours=2),
        "raw": {},
    }
    return Repository.objects.create(**{**fields, **overrides})


@pytest.fixture
def maintainer(client: Client) -> Client:
    user = User.objects.create_superuser("yue", "yue@example.com", "a-long-test-password")
    client.force_login(user)
    return client


@pytest.mark.django_db
@pytest.mark.parametrize("path", ["/admin/", CHANGELIST])
def test_AUTH1_admin_pages_send_visitors_to_the_login(client: Client, path: str) -> None:
    response = client.get(path)

    assert response.status_code == 302
    assert response["Location"].startswith("/admin/login/")


@pytest.mark.django_db
def test_AUTH2_the_public_api_never_asks_for_a_login(client: Client) -> None:
    # Fresh against the real clock: the view compares with timezone.now(), and a repo older than
    # 24 hours would make it call GitHub (CI has no token).
    fresh = timezone.now()
    make_repo("pallets/flask", fetched_at=fresh, health_fetched_at=fresh, ai_fetched_at=fresh)

    assert client.get("/api/rankings").status_code == 200
    assert client.get("/api/repos/pallets/flask").status_code != 302


@pytest.mark.django_db
def test_AUTH3_a_maintainer_sees_and_searches_the_watch_list(maintainer: Client) -> None:
    make_repo("pallets/flask", stargazers_count=70000)
    make_repo("django/django", stargazers_count=80000)

    everything = maintainer.get(CHANGELIST)
    searched = maintainer.get(CHANGELIST, {"q": "flask"})

    assert everything.status_code == 200
    assert b"pallets/flask" in everything.content and b"django/django" in everything.content
    assert b"pallets/flask" in searched.content and b"django/django" not in searched.content


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("action", "field"),
    [("queue_ai_rescan", "ai_fetched_at"), ("queue_health_refetch", "health_fetched_at")],
)
def test_AUTH4_a_maintainer_can_queue_a_refresh(
    maintainer: Client, action: str, field: str
) -> None:
    chosen = make_repo("pallets/flask")
    other = make_repo("django/django")

    response = maintainer.post(CHANGELIST, {"action": action, "_selected_action": [chosen.pk]})

    assert response.status_code == 302
    chosen.refresh_from_db()
    other.refresh_from_db()
    assert getattr(chosen, field) is None
    assert getattr(other, field) is not None


@pytest.mark.django_db
def test_AUTH5_github_data_is_read_only_and_repos_cannot_be_added_by_hand(
    maintainer: Client,
) -> None:
    repo = make_repo("pallets/flask", stargazers_count=70000)

    assert maintainer.get(CHANGELIST + "add/").status_code == 403
    maintainer.post(f"{CHANGELIST}{repo.pk}/change/", {"stargazers_count": 1, "full_name": "x/y"})
    repo.refresh_from_db()
    assert (repo.stargazers_count, repo.full_name) == (70000, "pallets/flask")


def test_AUTH6_production_cookies_are_https_only_behind_vercels_proxy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setenv("DJANGO_SECRET_KEY", "test-only")
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_DB", raising=False)

    settings = runpy.run_path(str(REPO_ROOT / "backend" / "config" / "settings.py"))

    assert settings["SESSION_COOKIE_SECURE"] is True
    assert settings["CSRF_COOKIE_SECURE"] is True
    assert settings["SECURE_PROXY_SSL_HEADER"] == ("HTTP_X_FORWARDED_PROTO", "https")


def test_AUTH6_local_runs_keep_plain_http_cookies(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("VERCEL", "DEBUG", "DATABASE_URL", "POSTGRES_DB"):
        monkeypatch.delenv(name, raising=False)

    settings = runpy.run_path(str(REPO_ROOT / "backend" / "config" / "settings.py"))

    assert settings["SESSION_COOKIE_SECURE"] is False


def test_AUTH7_vercel_sends_admin_and_static_to_django() -> None:
    routes = json.loads((REPO_ROOT / "vercel.json").read_text())["routes"]

    assert {"src": "/admin/(.*)", "dest": "api/index.py"} in routes
    assert {"src": "/static/(.*)", "dest": "api/index.py"} in routes


@pytest.mark.django_db
def test_AUTH7_the_admin_stylesheet_is_served(client: Client) -> None:
    response = client.get("/static/admin/css/base.css")

    assert response.status_code == 200
