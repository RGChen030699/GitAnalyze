"""Claude Code hooks (.claude/hooks). PreToolUse blocks edits to .env files and committed
migrations; PostToolUse formats and lints edited Python files. Exit code 2 blocks or reports."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HOOKS = ROOT / ".claude" / "hooks"
COMMITTED_MIGRATION = "backend/repositories/migrations/0001_initial.py"


def run_hook(script: str, tool: str, file_path: str) -> subprocess.CompletedProcess[str]:
    payload = {"tool_name": tool, "tool_input": {"file_path": file_path}, "cwd": str(ROOT)}
    return subprocess.run(
        [sys.executable, str(HOOKS / script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"CLAUDE_PROJECT_DIR": str(ROOT), "PATH": "/usr/bin:/bin"},
        check=False,
    )


@pytest.mark.parametrize("path", [".env", ".env.local", "backend/.env"])
def test_HOOK_blocks_edits_to_env_files(path: str) -> None:
    result = run_hook("protect_files.py", "Edit", str(ROOT / path))

    assert result.returncode == 2
    assert ".env" in result.stderr


def test_HOOK_allows_the_env_example() -> None:
    assert run_hook("protect_files.py", "Edit", str(ROOT / ".env.example")).returncode == 0


def test_HOOK_blocks_edits_to_committed_migrations() -> None:
    result = run_hook("protect_files.py", "Write", str(ROOT / COMMITTED_MIGRATION))

    assert result.returncode == 2
    assert "create a new migration" in result.stderr


def test_HOOK_allows_a_new_uncommitted_migration() -> None:
    new = ROOT / "backend/repositories/migrations/0999_not_committed.py"

    assert run_hook("protect_files.py", "Write", str(new)).returncode == 0


def test_HOOK_allows_ordinary_edits() -> None:
    assert (
        run_hook("protect_files.py", "Edit", str(ROOT / "backend/config/urls.py")).returncode == 0
    )


def test_HOOK_settings_wire_both_hooks_to_file_edits() -> None:
    hooks = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]

    pre = hooks["PreToolUse"][0]
    post = hooks["PostToolUse"][0]
    assert {"Edit", "Write", "MultiEdit"} <= set(pre["matcher"].split("|"))
    assert "protect_files.py" in pre["hooks"][0]["command"]
    assert {"Edit", "Write", "MultiEdit"} <= set(post["matcher"].split("|"))
    assert "format_python.py" in post["hooks"][0]["command"]


def test_HOOK_formatter_ignores_files_that_are_not_python(tmp_path: Path) -> None:
    note = tmp_path / "notes.md"
    note.write_text("x  =  1\n")

    assert run_hook("format_python.py", "Write", str(note)).returncode == 0
    assert note.read_text() == "x  =  1\n"


@pytest.mark.skipif(shutil.which("ruff") is None, reason="needs ruff on PATH")
def test_HOOK_formatter_formats_an_edited_python_file(tmp_path: Path) -> None:
    script = tmp_path / "messy.py"
    script.write_text("x  =  1\n")
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(script)}}
    ruff_dir = str(Path(shutil.which("ruff") or "").parent)

    result = subprocess.run(
        [sys.executable, str(HOOKS / "format_python.py")],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={"PATH": f"{ruff_dir}:/usr/bin:/bin"},
        check=False,
    )

    assert result.returncode == 0
    assert script.read_text() == "x = 1\n"
