"""Admin "Run full refresh now" (FR): start the daily refresh workflow on demand.

A full refresh runs for up to 90 minutes and spends much of the GitHub budget, so it starts only
from the maintainer admin, never while one is running, and at most once an hour.
"""

import math
from dataclasses import dataclass
from datetime import timedelta

import requests
from django.conf import settings
from django.utils import timezone
from github_client.workflows import WorkflowRequestError, WorkflowRun, dispatch, recent_runs

WORKFLOW = "refresh-rankings.yml"
COOLDOWN = timedelta(hours=1)


@dataclass(frozen=True)
class Outcome:
    started: bool
    message: str
    link: str | None = None


def runs_page() -> str:
    return f"https://github.com/{settings.GITHUB_REPOSITORY}/actions/workflows/{WORKFLOW}"


def start_full_refresh() -> Outcome:
    token = settings.GITHUB_DISPATCH_TOKEN
    if not token:
        return Outcome(
            False,
            "Full refresh isn't set up yet: add GITHUB_DISPATCH_TOKEN to the backend's "
            "environment variables in Vercel.",
        )
    repo = settings.GITHUB_REPOSITORY
    try:
        runs = recent_runs(token, repo, WORKFLOW)
        blocked = _why_not(runs)
        if blocked:
            return blocked
        dispatch(token, repo, WORKFLOW)
    except (WorkflowRequestError, requests.RequestException) as error:
        return Outcome(False, f"GitHub didn't start the refresh ({error}).", runs_page())
    return Outcome(True, "Full refresh started. It takes up to 90 minutes to finish.", runs_page())


def _why_not(runs: list[WorkflowRun]) -> Outcome | None:
    active = next((run for run in runs if run.is_active), None)
    if active:
        return Outcome(False, "A full refresh is already running.", active.html_url)
    if runs:
        latest = max(runs, key=lambda run: run.created_at)
        since = timezone.now() - latest.created_at
        if since < COOLDOWN:
            minutes = max(1, math.ceil((COOLDOWN - since).total_seconds() / 60))
            return Outcome(
                False,
                f"A full refresh started less than an hour ago. Try again in {minutes} minutes.",
                latest.html_url,
            )
    return None
