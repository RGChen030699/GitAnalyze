"""PreToolUse hook: block edits Claude must never make.

- `.env` files hold secrets (`.env.example` is fine: it has none).
- Committed migrations must not change (CLAUDE.md); new, uncommitted ones are allowed.

Reads the tool call as JSON on stdin. Exit 2 blocks the edit; stderr tells Claude why.
"""

import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath


def is_env_file(path: PurePosixPath) -> bool:
    return (path.name == ".env" or path.name.startswith(".env.")) and path.name != ".env.example"


def is_migration(path: PurePosixPath) -> bool:
    return path.parent.name == "migrations" and path.suffix == ".py" and path.name != "__init__.py"


def is_committed(project: Path, relative: str) -> bool:
    result = subprocess.run(
        ["git", "ls-files", "--error-unmatch", relative],
        cwd=project,
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def reason_to_block(project: Path, file_path: str) -> str | None:
    absolute = Path(file_path) if os.path.isabs(file_path) else project / file_path
    try:
        relative = absolute.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        relative = absolute.as_posix()
    path = PurePosixPath(relative)
    if is_env_file(path):
        return f"Blocked: {relative} holds secrets. Give the user the change to make themselves."
    if is_migration(path) and is_committed(project, relative):
        return f"Blocked: {relative} is a committed migration; create a new migration instead."
    return None


def main() -> int:
    payload = json.load(sys.stdin)
    file_path = (payload.get("tool_input") or {}).get("file_path") or ""
    if not file_path:
        return 0
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")
    reason = reason_to_block(project, file_path)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
