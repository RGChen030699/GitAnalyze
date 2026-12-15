"""PostToolUse hook: format and lint each Python file Claude edits.

Runs `ruff format` and `ruff check --fix` on the edited file. If problems remain, exits 2 so
Claude sees them and fixes them (the edit itself already happened). Skips quietly when the file
isn't Python or ruff isn't installed.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    payload = json.load(sys.stdin)
    file_path = (payload.get("tool_input") or {}).get("file_path") or ""
    path = Path(file_path)
    ruff = shutil.which("ruff")
    if path.suffix != ".py" or not path.is_file() or ruff is None:
        return 0
    subprocess.run([ruff, "format", "--quiet", str(path)], check=False)
    lint = subprocess.run(
        [ruff, "check", "--fix", "--quiet", str(path)], capture_output=True, text=True, check=False
    )
    if lint.returncode != 0:
        print(f"ruff found problems in {path}:\n{lint.stdout}{lint.stderr}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
