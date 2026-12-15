"""CLAUDE.md is split into @import modules (P3). A broken path would silently drop rules from
Claude's context, so every import must point at a real file, including nested imports."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMPORT = re.compile(r"^@(\S+)\s*$", re.MULTILINE)


def imports_of(path: Path) -> list[Path]:
    return [ROOT / target for target in IMPORT.findall(path.read_text())]


def test_CLAUDE_md_imports_the_project_rules_as_modules() -> None:
    modules = [p.relative_to(ROOT).as_posix() for p in imports_of(ROOT / "CLAUDE.md")]

    for name in ("commands", "architecture", "conventions", "testing", "git", "rules"):
        assert f"docs/claude/{name}.md" in modules


def test_CLAUDE_md_imports_all_resolve_including_nested() -> None:
    seen: set[Path] = set()
    queue = [ROOT / "CLAUDE.md"]
    while queue:
        current = queue.pop()
        for target in imports_of(current):
            assert target.is_file(), f"{current.relative_to(ROOT)} imports missing {target}"
            if target not in seen:
                seen.add(target)
                queue.append(target)


def test_SEC_security_rules_and_definition_of_done_load_every_session() -> None:
    modules = [p.relative_to(ROOT).as_posix() for p in imports_of(ROOT / "CLAUDE.md")]
    security = ROOT / "docs" / "claude" / "security.md"

    assert "docs/claude/security.md" in modules
    assert "docs/security/definition-of-done.md" in [
        p.relative_to(ROOT).as_posix() for p in imports_of(security)
    ]
    assert "docs/security/owasp-checklist.md" in security.read_text()


def test_SEC_security_reviewer_agent_is_read_only() -> None:
    agent = (ROOT / ".claude" / "agents" / "security-reviewer.md").read_text()
    tools = re.search(r"^tools:\s*(.+)$", agent, re.MULTILINE)

    assert "name: security-reviewer" in agent
    assert tools is not None
    assert {t.strip() for t in tools.group(1).split(",")} <= {"Read", "Glob", "Grep"}
    assert "docs/security/owasp-checklist.md" in agent
