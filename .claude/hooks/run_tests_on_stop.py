"""Stop hook: run the test suite before Claude finishes, and block finishing while it is red.

- Skips when `stop_hook_active` is true (Claude is already continuing because of this hook), so
  it can never loop.
- Skips when no Python file changed in the working tree, so docs-only turns stay fast.
- Runs `python -m pytest -q -x` from the project (the project's `.venv` Python if there is one).
- Red: exit 2 with the tail of pytest's output on stderr, which Claude reads as the reason to keep
  going. Fails open (exit 0 with a note) when pytest can't start or times out.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

TIMEOUT_SECONDS = 300
TAIL_LINES = 30
PYTEST_EXIT_OK = {0, 5}  # 5: no tests collected


def read_payload(raw: str) -> dict[str, Any]:
    try:
        payload = json.loads(raw)
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def python_files_changed(project: Path) -> bool:
    try:
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=project,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return False
    return any(line.rstrip().endswith(".py") for line in status.stdout.splitlines())


def python_for(project: Path) -> str:
    venv_python = project / ".venv" / "bin" / "python"
    return str(venv_python) if venv_python.exists() else sys.executable


def run_pytest(project: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [python_for(project), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SECONDS,
        check=False,
    )


def tail(text: str) -> str:
    return "\n".join(text.strip().splitlines()[-TAIL_LINES:])


def main() -> int:
    payload = read_payload(sys.stdin.read())
    if payload.get("stop_hook_active"):
        return 0
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")
    if not python_files_changed(project):
        return 0
    try:
        result = run_pytest(project)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"Stop hook could not run the tests ({error}); not blocking.", file=sys.stderr)
        return 0
    output = result.stdout + result.stderr
    if "No module named pytest" in output:
        print("Stop hook could not run the tests (pytest not installed).", file=sys.stderr)
        return 0
    if result.returncode in PYTEST_EXIT_OK:
        return 0
    print(f"Tests are failing; fix them before finishing:\n{tail(output)}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
