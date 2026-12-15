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
