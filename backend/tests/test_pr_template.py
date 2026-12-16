"""Every PR carries AI disclosure metadata (% AI-generated, tool, human review) and a C.L.E.A.R.
review checklist, through GitHub's pull request template."""

from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[2] / ".github" / "pull_request_template.md"


def test_PR_template_asks_for_ai_disclosure_metadata() -> None:
    text = TEMPLATE.read_text()

    for field in ("AI-generated:", "Tool:", "Human review:"):
        assert field in text, field


def test_PR_template_has_the_clear_review_checklist() -> None:
    text = TEMPLATE.read_text()

    for step in ("C: Context", "L: Logic", "E: Evidence", "A: Architecture", "R: Risk"):
        assert step in text, step


def test_PR_template_links_the_definition_of_done() -> None:
    assert "docs/security/definition-of-done.md" in TEMPLATE.read_text()
