"""Pre-commit secrets detection (Security gate 1): gitleaks runs on every local commit, pinned to
the same version as the CI scan, so a secret is stopped before it ever reaches a commit."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_SEC_gitleaks_runs_as_a_pre_commit_hook() -> None:
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    repos = {repo["repo"]: repo for repo in config["repos"]}
    gitleaks = repos["https://github.com/gitleaks/gitleaks"]

    assert [hook["id"] for hook in gitleaks["hooks"]] == ["gitleaks"]


def test_SEC_pre_commit_gitleaks_matches_the_ci_version() -> None:
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    local = next(r for r in config["repos"] if r["repo"].endswith("/gitleaks"))["rev"]
    ci = re.search(
        r'GITLEAKS_VERSION: "([\d.]+)"', (ROOT / ".github/workflows/security.yml").read_text()
    )

    assert ci is not None
    assert local == f"v{ci.group(1)}"


def test_SEC_readme_says_how_to_turn_it_on() -> None:
    assert "pre-commit install" in (ROOT / "README.md").read_text()
