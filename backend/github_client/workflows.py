"""Start and inspect GitHub Actions workflow runs (the admin's "Run full refresh now").

Uses its own token (GITHUB_DISPATCH_TOKEN), separate from the read-only data token, because
starting a workflow needs the "Actions: write" permission.
"""

from dataclasses import dataclass
from datetime import datetime

import requests

from github_client.client import API_BASE_URL

TIMEOUT_SECONDS = 15
ACTIVE_STATUSES = frozenset({"queued", "in_progress", "waiting", "requested", "pending"})


class WorkflowRequestError(Exception):
    """GitHub refused or failed a workflow request."""


@dataclass(frozen=True)
class WorkflowRun:
    status: str
    created_at: datetime
    html_url: str

    @property
    def is_active(self) -> bool:
        return self.status in ACTIVE_STATUSES


def _headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _workflow_url(repo: str, workflow: str) -> str:
    return f"{API_BASE_URL}/repos/{repo}/actions/workflows/{workflow}"


def recent_runs(token: str, repo: str, workflow: str) -> list[WorkflowRun]:
    response = requests.get(
        f"{_workflow_url(repo, workflow)}/runs",
        headers=_headers(token),
        params={"per_page": 5},
        timeout=TIMEOUT_SECONDS,
    )
    if response.status_code != 200:
        raise WorkflowRequestError(_reason(response))
    return [
        WorkflowRun(
            status=run["status"],
            created_at=datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")),
            html_url=run["html_url"],
        )
        for run in response.json().get("workflow_runs", [])
    ]


def dispatch(token: str, repo: str, workflow: str, ref: str = "main") -> None:
    response = requests.post(
        f"{_workflow_url(repo, workflow)}/dispatches",
        headers=_headers(token),
        json={"ref": ref},
        timeout=TIMEOUT_SECONDS,
    )
    if response.status_code != 204:
        raise WorkflowRequestError(_reason(response))


def _reason(response: requests.Response) -> str:
    try:
        message = response.json().get("message", "")
    except ValueError:
        message = ""
    return f"HTTP {response.status_code}" + (f": {message}" if message else "")
