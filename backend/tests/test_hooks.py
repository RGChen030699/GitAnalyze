"""Claude Code hooks (.claude/hooks). PreToolUse blocks edits to .env files and committed
migrations; PostToolUse formats and lints edited Python files; Stop runs the tests and blocks
finishing while they fail. Exit code 2 blocks or reports."""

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


# --- Stop hook: run the tests before Claude finishes -----------------------------------------

PASSING_TEST = "def test_ok():\n    assert True\n"
FAILING_TEST = "def test_broken():\n    assert 1 == 2, 'marker-from-failing-test'\n"


def git(project: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=project,
        capture_output=True,
        check=True,
    )


def make_project(tmp_path: Path, test_body: str, *, commit: bool = False) -> Path:
    project = tmp_path / "project"
    project.mkdir()
    git(project, "init", "-q")
    (project / "test_sample.py").write_text(test_body)
    if commit:
        git(project, "add", ".")
        git(project, "commit", "-q", "-m", "init")
    return project


def run_stop_hook(project: Path, stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOKS / "run_tests_on_stop.py")],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=project,
        env={"CLAUDE_PROJECT_DIR": str(project), "PATH": "/usr/bin:/bin"},
        check=False,
    )


def stop_payload(*, active: bool = False) -> str:
    return json.dumps({"hook_event_name": "Stop", "stop_hook_active": active})


def test_HOOK_stop_skips_when_already_continuing_from_a_stop_hook(tmp_path: Path) -> None:
    project = make_project(tmp_path, FAILING_TEST)

    result = run_stop_hook(project, stop_payload(active=True))

    assert result.returncode == 0


def test_HOOK_stop_skips_when_no_python_files_changed(tmp_path: Path) -> None:
    project = make_project(tmp_path, FAILING_TEST, commit=True)
    (project / "notes.md").write_text("docs only\n")

    result = run_stop_hook(project, stop_payload())

    assert result.returncode == 0


def test_HOOK_stop_allows_finishing_when_tests_pass(tmp_path: Path) -> None:
    project = make_project(tmp_path, PASSING_TEST)

    result = run_stop_hook(project, stop_payload())

    assert result.returncode == 0


def test_HOOK_stop_blocks_finishing_when_tests_fail(tmp_path: Path) -> None:
    project = make_project(tmp_path, FAILING_TEST)

    result = run_stop_hook(project, stop_payload())

    assert result.returncode == 2
    assert "Tests are failing" in result.stderr
    assert "marker-from-failing-test" in result.stderr
    assert "test_broken" in result.stderr


def test_HOOK_stop_reason_keeps_only_the_tail_of_pytest_output(tmp_path: Path) -> None:
    noisy = "def test_noisy():\n    for i in range(200):\n        print(i)\n    assert False\n"
    project = make_project(tmp_path, noisy)

    result = run_stop_hook(project, stop_payload())

    assert result.returncode == 2
    assert "Tests are failing" in result.stderr
    assert len(result.stderr.splitlines()) <= 35


def test_HOOK_stop_ignores_bad_input_without_crashing(tmp_path: Path) -> None:
    project = make_project(tmp_path, PASSING_TEST)

    result = run_stop_hook(project, "not json")

    assert result.returncode == 0
    assert "Traceback" not in result.stderr


def test_HOOK_stop_fails_open_when_pytest_cannot_start(tmp_path: Path) -> None:
    project = make_project(tmp_path, FAILING_TEST)
    broken = project / ".venv" / "bin" / "python"
    broken.parent.mkdir(parents=True)
    broken.write_text("not an executable")

    result = run_stop_hook(project, stop_payload())

    assert result.returncode == 0
    assert "could not run" in result.stderr


def test_HOOK_settings_wire_the_stop_hook_to_the_test_runner() -> None:
    hooks = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]

    stop = hooks["Stop"][0]["hooks"][0]
    assert stop["type"] == "command"
    assert "run_tests_on_stop.py" in stop["command"]
    assert stop["timeout"] > 0
