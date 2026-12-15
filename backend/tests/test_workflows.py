"""Supply chain (OWASP A03, issue #16): every GitHub Action is pinned to a full commit SHA, and
Dependabot keeps the pins and our Python requirements up to date."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*(\S+)(.*)$", re.MULTILINE)
PINNED = re.compile(r"^[\w.-]+/[\w.-]+(/[\w./-]+)?@[0-9a-f]{40}$")


@pytest.mark.parametrize("workflow", WORKFLOWS, ids=lambda p: p.name)
def test_A03_every_action_is_pinned_to_a_commit_sha_with_its_version(workflow: Path) -> None:
    uses = USES.findall(workflow.read_text())

    assert uses, f"{workflow.name} uses no actions?"
    for action, comment in uses:
        assert PINNED.match(action), f"{workflow.name}: {action} is not pinned to a commit SHA"
        assert re.search(r"#\s*v\d", comment), f"{workflow.name}: {action} has no version comment"


def test_A03_dependabot_updates_actions_and_pip_weekly() -> None:
    config = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text())
    updates = {u["package-ecosystem"]: u for u in config["updates"]}

    assert updates["github-actions"]["schedule"]["interval"] == "weekly"
    assert updates["pip"]["schedule"]["interval"] == "weekly"
